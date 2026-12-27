#!/usr/bin/env python3
"""Run an interactive Infinity TUI and keep private, content-free progress logs."""

import hashlib
import json
import os
import re
import subprocess
import sys
import time
from collections import deque
from datetime import UTC, datetime
from pathlib import Path

MODEL = "gpt-6.3-astra"
ROOT = Path.home() / ".local/state/codex-infinity/runs"


def signature(text):
    return hashlib.blake2s(text.encode(), digest_size=16).digest()


class Monitor:
    def __init__(self, emit, *, resumed=False):
        self.emit = emit
        self.calls = deque(maxlen=12)
        self.replies = deque(maxlen=9)
        self.tools = self.turn = 0
        self.state = "starting"
        self.usage = {}
        self.baseline = None if resumed else {}

    def metrics(self):
        if self.baseline is None:
            return self.usage
        delta = {k: v - self.baseline.get(k, 0) for k, v in self.usage.items()}
        if any(v < 0 for v in delta.values()):
            return self.usage
        return {**self.usage, "turn_tokens": delta} if delta else {}

    def observe(self, event):
        p = event.get("payload", {})
        kind = p.get("type", event.get("type"))
        if kind == "token_count":
            totals = (p.get("info") or {}).get("total_token_usage") or {}
            if isinstance(totals.get("input_tokens"), int):
                self.usage = {
                    "uncached": max(
                        0, totals["input_tokens"] - totals.get("cached_input_tokens", 0)
                    ),
                    "cached": totals.get("cached_input_tokens", 0),
                    "output": totals.get("output_tokens", 0),
                }
        elif kind == "task_started":
            if self.usage:
                self.baseline = self.usage
            self.turn += 1
            self.state = "running"
            self.emit("start", turn=self.turn)
        elif kind == "turn_context":
            correct = p.get("model") == MODEL
            self.emit("context", astra63=correct, xhigh=p.get("effort") == "xhigh")
            if not correct:
                self.emit("alert", reason="unexpected-model")
        elif kind in ("function_call", "custom_tool_call"):
            self.tools += 1
            args = str(p.get("arguments") or p.get("input") or "")
            if not args or "wait" in str(p.get("name", "")) or "write_stdin" in args:
                return
            self.calls.append(signature(args))
            if len(self.calls) == 12 and len(set(self.calls)) <= 3:
                self.emit("alert", reason="repeating-tool-cycle", turn=self.turn)
                self.calls.clear()
        elif kind == "task_complete":
            self.state = "waiting"
            text = p.get("last_agent_message") or ""
            normalized = re.sub(r"[\d\W_]+", "", text[:2048].casefold())[:512]
            self.emit(
                "complete",
                turn=self.turn,
                tools=self.tools,
                **self.metrics(),
                stop=text.rstrip().endswith("[auto-next-stop]"),
            )
            if normalized:
                self.replies.append(signature(normalized))
                if self.replies.count(self.replies[-1]) >= 3:
                    self.emit("alert", reason="repeated-outcome", turn=self.turn)
        elif kind in ("turn_aborted", "error"):
            self.state = kind
            self.emit(kind, turn=self.turn)


def rollout(pid):
    # CIB spawns the Rust TUI as a child. Never use a global most-recent session.
    pids = [str(pid)]
    for parent in pids:
        if len(pids) > 24:
            break
        children = subprocess.run(
            ["pgrep", "-P", parent], capture_output=True, text=True, check=False
        )
        pids.extend(children.stdout.split())
    result = subprocess.run(
        ["lsof", "-nP", "-p", ",".join(pids), "-Fn"],
        capture_output=True,
        text=True,
        check=False,
    )
    for row in result.stdout.splitlines():
        if (
            row.startswith("n/")
            and "/sessions/" in row
            and re.search(r"/rollout-[^/]+\.jsonl$", row)
        ):
            return Path(row[1:])
    return None


def report(path, now):
    # Read only the monitor log, never prompts or rollout contents.
    records = []
    for line in path.read_bytes().splitlines():
        try:
            records.append(json.loads(line))
        except ValueError:
            continue
    if not records:
        return {"state": "starting"}
    latest = records[-1]
    pulse = next((r for r in reversed(records) if r["event"] == "heartbeat"), {})
    totals = next((r for r in reversed(records) if "uncached" in r), {})
    life = next(
        (
            r
            for r in reversed(records)
            if r["event"]
            in ("start", "complete", "exit", "turn_aborted", "error", "heartbeat")
        ),
        latest,
    )
    state = life.get("state", life["event"])
    age = max(0, int(now - datetime.fromisoformat(latest["utc"]).timestamp()))
    alerts = [r["reason"] for r in records if r["event"] == "alert"]
    if state != "exit" and age > 180:
        alerts.append("stale-monitor")
    if state == "running":
        previous = [
            r
            for r in records
            if r["event"] == "heartbeat"
            and r["turn"] == pulse["turn"]
            and r["tools"] == pulse["tools"]
        ]
        if (
            previous
            and now - datetime.fromisoformat(previous[0]["utc"]).timestamp() >= 900
        ):
            alerts.append("no-new-tools-for-15-minutes")
    return {
        "state": state,
        "turn": life.get("turn", pulse.get("turn", 0)),
        "tools": life.get("tools", pulse.get("tools", 0)),
        "age_seconds": age,
        "alerts": alerts[-5:],
        **{k: totals[k] for k in ("uncached", "cached", "output") if k in totals},
        **(
            {"turn_tokens": totals["turn_tokens"]}
            if "turn_tokens" in totals
            and totals.get("turn") == life.get("turn", pulse.get("turn"))
            else {}
        ),
    }


def status(path, watch):
    while True:
        info = report(path, time.time())
        print(
            datetime.now().isoformat(timespec="seconds"), json.dumps(info), flush=True
        )
        if not watch or info["state"] == "exit" or "stale-monitor" in info["alerts"]:
            return
        time.sleep(60)


def run(argv):
    if not argv or argv[0] not in ("nxhni", "cibni"):
        raise SystemExit("Expected nxhni or cibni")
    alias, *args = argv
    if args in (["--monitor-status"], ["--monitor-watch"]):
        latest = max(
            ROOT.glob(f"{alias}-*.jsonl"), key=lambda p: p.stat().st_mtime, default=None
        )
        if latest is None:
            raise SystemExit("No monitor logs for this launcher")
        return status(latest, args[0] == "--monitor-watch")
    for i, arg in enumerate(args):
        if arg == "--":
            break
        cfg = args[i + 1] if arg in ("-c", "--config") and i + 1 < len(args) else ""
        if arg.startswith(("-c", "--config=")):
            cfg = arg.removeprefix("--config=").removeprefix("-c").lstrip("=") or cfg
        if (
            arg == "--model"
            or arg.startswith(("-m", "--model="))
            or cfg.partition("=")[0].strip() in {"model", "model_reasoning_effort"}
        ):
            raise SystemExit(
                "This shortcut pins gpt-6.3-astra xhigh. Use the regular CLI to change models."
            )
    backend = os.environ.get("CIB_CODEX") or str(
        Path.home() / ".local/share/codex-infinity/current/bin/codex"
    )
    prefix = (
        [backend]
        if alias == "nxhni"
        else [str(Path.home() / ".local/bin/cib"), "agent"]
    )
    cmd = [
        *prefix,
        "--yolo",
        "-m",
        MODEL,
        "-c",
        "model_reasoning_effort=xhigh",
        "-c",
        "tool_output_token_limit=1600",
        "--auto-next-steps",
        "--auto-next-idea",
        *args,
    ]
    env = {**os.environ, "CIB_CODEX": backend}
    env.setdefault("CODEX_INFINITY_LOCAL_NEXT", "1")
    if "--help" in args or "--version" in args:
        os.execvpe(cmd[0], cmd, env)
    ROOT.mkdir(mode=0o700, parents=True, exist_ok=True)
    ROOT.chmod(0o700)
    name = f"{alias}-{time.strftime('%Y%m%d-%H%M%S')}-{os.getpid()}.jsonl"
    path = ROOT / name

    def emit(event, **fields):
        if path.exists() and path.stat().st_size > 2_000_000:
            path.replace(path.with_suffix(".previous"))
        data = {
            "utc": datetime.now(UTC).isoformat(timespec="seconds"),
            "event": event,
            **fields,
        }
        with os.fdopen(
            os.open(path, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o600), "a"
        ) as out:
            out.write(json.dumps(data) + "\n")

    print(f"Infinity monitor: {path}", file=sys.stderr, flush=True)
    child = subprocess.Popen(cmd, env=env)
    emit(
        "launch",
        pid=child.pid,
        launcher=alias,
        model=MODEL,
        local_next=env["CODEX_INFINITY_LOCAL_NEXT"] == "1",
    )
    watcher = Monitor(emit, resumed="resume" in args)
    stream = None
    pulse = time.monotonic()
    while child.poll() is None:
        try:
            if stream is None:
                source = rollout(child.pid)
                if source:
                    stream = source.open("rb")
                    emit("attached", session=source.stem[-36:])
                    if "resume" in args:
                        stream.seek(0, 2)
            if stream:
                for _ in range(4096):
                    pos = stream.tell()
                    line = stream.readline()
                    if not line.endswith(b"\n"):
                        stream.seek(pos)
                        break
                    try:
                        watcher.observe(json.loads(line))
                    except (ValueError, TypeError, AttributeError):
                        emit("skipped-record")
            if time.monotonic() - pulse >= 60:
                emit(
                    "heartbeat",
                    turn=watcher.turn,
                    tools=watcher.tools,
                    state=watcher.state,
                    attached=bool(stream),
                    **watcher.metrics(),
                )
                pulse = time.monotonic()
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            continue
        except KeyboardInterrupt:
            continue
        except OSError:
            emit("monitor-unavailable")
            time.sleep(10)
    emit("exit", code=child.returncode)
    return child.returncode


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
