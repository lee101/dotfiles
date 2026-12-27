import json
import unittest
from unittest.mock import Mock, patch

import infinity_run as app


class MonitorTests(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.monitor = app.Monitor(
            lambda name, **data: self.events.append((name, data))
        )

    def send(self, kind, **data):
        self.monitor.observe({"payload": {"type": kind, **data}})

    def test_cycle(self):
        for i in range(12):
            self.send("custom_tool_call", name="exec", input=f"private-{i % 3}")
        self.assertEqual(
            self.events, [("alert", {"reason": "repeating-tool-cycle", "turn": 0})]
        )
        for i in range(24):
            self.send("function_call", name="wait", arguments="private")
            self.send("custom_tool_call", name="exec", input=f"private-{i}")
        self.assertEqual(len(self.events), 1)

    def test_rephrased_counts_and_privacy(self):
        for i in range(3):
            self.send("task_started")
            self.send("task_complete", last_agent_message=f"Private summary #{i}.")
        self.assertEqual(self.events[-1][1]["reason"], "repeated-outcome")
        self.assertNotIn("private", str(self.events).lower())

    def test_model(self):
        self.send("turn_context", model="other")
        self.assertEqual(self.events[-1][1]["reason"], "unexpected-model")
        for args in [
            ["-mfoo"],
            ["--model=foo"],
            ["-c", "model=foo"],
            ["--config=model_reasoning_effort=low"],
        ]:
            with self.assertRaises(SystemExit):
                app.run(["nxhni", *args])

    def test_launchers(self):
        for alias in ("nxhni", "cibni"):
            with (
                patch.object(app.os, "execvpe", side_effect=SystemExit) as launch,
                self.assertRaises(SystemExit),
            ):
                app.run([alias, "--help"])
            cmd = launch.call_args.args[1]
            self.assertEqual(cmd[cmd.index("-m") + 1], app.MODEL)
            self.assertIn("tool_output_token_limit=1600", cmd)
            self.assertEqual(launch.call_args.args[2]["CODEX_INFINITY_LOCAL_NEXT"], "1")
            self.assertEqual("agent" in cmd, alias == "cibni")
            self.assertTrue(
                {
                    "--auto-next-steps",
                    "--auto-next-idea",
                    "--yolo",
                    "model_reasoning_effort=xhigh",
                }.issubset(cmd)
            )

    def test_stale_and_quiet(self):
        log = Mock()

        def pulse(timestamp, tools):
            return json.dumps(
                {
                    "event": "heartbeat",
                    "utc": f"2026-01-01T00:{timestamp}:00+00:00",
                    "tools": tools,
                    "state": "running",
                    "turn": 1,
                }
            )

        log.read_bytes.return_value = (
            pulse("00", 2) + "\n" + pulse("16", 2) + "\n{"
        ).encode()
        now = app.datetime.fromisoformat("2026-01-01T00:16:00+00:00").timestamp()
        self.assertEqual(
            app.report(log, now)["alerts"], ["no-new-tools-for-15-minutes"]
        )
        log.read_bytes.return_value = (pulse("00", 2) + "\n" + pulse("16", 3)).encode()
        self.assertEqual(app.report(log, now)["alerts"], [])
        self.assertEqual(app.report(log, now + 181)["alerts"], ["stale-monitor"])

    def test_usage_excludes_cached_tokens(self):
        self.send("token_count", info=None)
        self.send(
            "token_count",
            info={
                "total_token_usage": {
                    "input_tokens": 5000,
                    "cached_input_tokens": 4900,
                    "output_tokens": 123,
                }
            },
        )
        self.send("task_complete", last_agent_message="checked")
        self.assertEqual(self.events[-1][1]["uncached"], 100)
        self.assertEqual(self.events[-1][1]["output"], 123)

    def test_per_turn_usage(self):
        for turn in (1, 2):
            self.send("task_started")
            self.send(
                "token_count",
                info={
                    "total_token_usage": {
                        "input_tokens": turn * 800,
                        "cached_input_tokens": turn * 500,
                        "output_tokens": turn * 17,
                    }
                },
            )
            self.send("task_complete")
        data = self.events[-1][1]
        self.assertEqual(data["output"], 34)
        self.assertEqual(
            data["turn_tokens"], {"uncached": 300, "cached": 500, "output": 17}
        )
        log = Mock()
        log.read_bytes.return_value = json.dumps(
            dict(data, event="complete", utc="2026-01-01T00:16:00+00:00")
        ).encode()
        self.assertEqual(app.report(log, 0)["turn_tokens"], data["turn_tokens"])
