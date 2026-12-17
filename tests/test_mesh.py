"""Offline only. No login, provider traffic or changes to user configuration."""

import asyncio
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.types import TextContent

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(os.getenv("MESH_TEST_SKILL", ROOT / "skills/agent-mesh-bootstrap")) / "scripts"
sys.path.insert(0, str(SCRIPTS))
import mesh


class Routes(unittest.TestCase):
    def test_plan_is_directional(self):
        for driver in mesh.HOSTS:
            workers = [w for w in mesh.HOSTS if w != driver]
            args = ["--driver", driver, "--allow", *workers]
            if "hermes" in workers:
                args.extend(["--hermes-provider", "local", "--hermes-model", "test"])
            plan = mesh.plan(mesh.options(["plan", *args]))
            self.assertIn(driver, plan["add"])
            self.assertIn("agent-mesh", plan["remove"])
            self.assertNotIn(driver, plan["workers"])
            self.assertEqual(set(plan["workers"]) | set(plan["missing"]) | set(plan["blocked"]), set(workers))

    def test_invalid_routes(self):
        for args in (["--allow", "agy"], ["--allow", "hermes"], ["--allow", "other"]):
            result = subprocess.run(
                [sys.executable, mesh.__file__, "plan", "--driver", "agy", *args],
                check=False,
                capture_output=True,
            )
            self.assertEqual(result.returncode, 2, result.stderr)

    def test_recursion_guard(self):
        result = subprocess.run(
            [sys.executable, mesh.__file__, "serve", "--driver", "agy"],
            env={**os.environ, "AGENT_MESH_LEAF": "1"},
            check=False,
            capture_output=True,
            timeout=10,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b"leaf", result.stderr)

    def test_worker_controls(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, HOME=tmp):
            with self.assertRaises(mesh.ReviewError):
                mesh.invocation("agy", "test", None, None)
            profile = Path(tmp) / ".gemini/config/agents/mesh-reviewer.md"
            profile.parent.mkdir(parents=True)
            profile.write_bytes((SCRIPTS.parent / "assets/mesh-reviewer.md").read_bytes())
            for worker in mesh.HOSTS:
                cmd, data = mesh.invocation(worker, "private material", "local", "demo")
                self.assertNotIn("private material", " ".join(cmd))
                self.assertIn(b"private material", data)
                self.assertIn(
                    {
                        "claude": "--strict-mcp-config",
                        "agy": "--agent",
                        "codex": "--ignore-user-config",
                        "hermes": "--safe-mode",
                    }[worker],
                    cmd,
                )
                if worker == "codex":
                    for feature in ("multi_agent", "shell_tool", "plugins", "apps"):
                        self.assertIn(feature, cmd)
                if worker == "claude":
                    self.assertEqual(cmd[cmd.index("--tools") + 1], "")
                if worker == "agy":
                    self.assertIn("excludeDefaultComponents: true", next(Path(tmp).rglob("*.md")).read_text())

    def test_final_events(self):
        # Protocol fixtures exercise parsers, not the installed providers.
        fixtures = {
            "codex": [
                {"type": "item.completed", "item": {"type": "agent_message", "text": "final"}},
                {"type": "turn.completed"},
            ],
            "claude": [{"type": "result", "subtype": "success", "is_error": False, "result": "final"}],
            "hermes": [{"type": "text", "text": "omit"}, {"type": "result", "exit_code": 0, "text": "final"}],
            "agy": [
                {"event": "init", "init": {"tools": []}},
                {"event": "result", "result": {"status": "SUCCESS", "response": "final"}},
            ],
        }
        for worker, events in fixtures.items():
            self.assertEqual(mesh.answer(worker, "\n".join(map(json.dumps, events)).encode()), "final")

    def test_refuse_failed_or_tool_using_runs(self):
        for worker in mesh.HOSTS:
            for data in (b"", b"not json", b"{}", b"[]", b'{"type":"result","is_error":true}'):
                with self.assertRaises(mesh.ReviewError):
                    mesh.answer(worker, data)
        with self.assertRaises(mesh.ReviewError):
            mesh.answer(
                "agy",
                b'{"event":"init","init":{"tools":["run_command"]}}\n{"event":"result","result":{"status":"SUCCESS","response":"text"}}',
            )
        with self.assertRaises(mesh.ReviewError):
            mesh.answer(
                "codex",
                b'{"type":"item.completed","item":{"type":"command_execution"}}\n{"type":"turn.completed"}',
            )


class Transport(unittest.IsolatedAsyncioTestCase):
    async def test_real_stdio(self):
        # Local process fixture, not a provider. Check what actually crosses the process boundary.
        with tempfile.TemporaryDirectory(prefix="mesh test ") as tmp:
            fixture = Path(tmp) / "claude"
            fixture.write_text(
                f"#!{sys.executable}\n"
                + """import json, os, sys
assert os.environ['AGENT_MESH_LEAF'] == '1'
assert 'ANTHROPIC_API_KEY' not in os.environ
assert not os.listdir('.')
assert '--strict-mcp-config' in sys.argv
prompt = sys.stdin.read()
if 'DENIAL_CASE' in prompt:
    print('Permission denied: private diagnostics', file=sys.stderr)
print(json.dumps(dict(type='result', subtype='success', is_error=False, result=prompt)))
"""
            )
            fixture.chmod(0o700)
            server = StdioServerParameters(
                command=sys.executable,
                args=[mesh.__file__, "serve", "--driver", "codex", "--worker", "claude=" + str(fixture)],
                env={"ANTHROPIC_API_KEY": "must-not-pass"},
            )
            async with stdio_client(server) as (r, w), ClientSession(r, w) as client:
                await client.initialize()
                status = await client.call_tool("mesh_status", {})
                assert isinstance(status.content[0], TextContent)
                self.assertIn("claude", status.content[0].text)
                for worker in ["codex", "hermes", "../claude"]:
                    blocked = await client.call_tool(
                        "review", {"worker": worker, "task": "check", "material": "x"}
                    )
                    self.assertTrue(blocked.isError)
                brief = {"worker": "claude", "task": "Draft a field plan", "material": "Low tide at noon"}
                planned = await client.call_tool("delegate", brief)
                self.assertFalse(planned.isError, planned.content)
                assert isinstance(planned.content[0], TextContent)
                self.assertIn(brief["task"], planned.content[0].text)
                self.assertIn(brief["material"], planned.content[0].text)
                self.assertNotIn("review", planned.content[0].text.lower())
                blocked = await client.call_tool("delegate", {**brief, "worker": "codex"})
                self.assertTrue(blocked.isError)
                request = {"worker": "claude", "task": "Check this", "material": "a; $(echo not-executed)"}
                reply = await client.call_tool("review", request)
                self.assertFalse(reply.isError, reply.content)
                assert isinstance(reply.content[0], TextContent)
                self.assertIn("$(echo not-executed)", reply.content[0].text)
                self.assertIn("independent review", reply.content[0].text)
                for tool in ("delegate", "review"):
                    empty = await client.call_tool(tool, {**brief, "task": " "})
                    self.assertTrue(empty.isError)
                    edge = await client.call_tool(tool, {**brief, "task": "x" * 4000})
                    self.assertFalse(edge.isError)
                denied = await client.call_tool("review", {**request, "material": "DENIAL_CASE"})
                self.assertTrue(denied.isError)
                self.assertNotIn("private diagnostics", str(denied))

    async def test_limit(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(mesh.ReviewError, "timed out"):
            await asyncio.wait_for(
                mesh.run([sys.executable, "-c", "import time; time.sleep(10)"], b"", tmp, 0.15), 3
            )
