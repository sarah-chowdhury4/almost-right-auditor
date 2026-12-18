"""Shared helpers for the fake command-line tools used in tests.

Every stub appends its arguments to the file named by STUB_CALLS (one JSON line
per call) and behaves according to STUB_SCENARIO. Later modules add scenarios.
"""

import json
import os
import sys
import time


def record(tool: str) -> str:
    """Log this call and return the active scenario name."""
    calls_path = os.environ.get("STUB_CALLS", "STUB_CALLS.jsonl")
    with open(calls_path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"tool": tool, "args": sys.argv[1:]}) + "\n")
    return os.environ.get("STUB_SCENARIO", "pass")


def run_common(scenario: str, ok_payload: dict) -> None:
    """Scenarios every stub supports: pass, fail, hang, garbage."""
    if scenario == "pass":
        print(json.dumps(ok_payload))
        sys.exit(0)
    if scenario == "fail":
        print(json.dumps({"ok": False, "error": "stub failure"}))
        sys.exit(1)
    if scenario == "hang":
        time.sleep(float(os.environ.get("STUB_HANG_SECONDS", "3600")))
        sys.exit(0)
    if scenario == "garbage":
        print("this is not json")
        sys.exit(0)
    print(json.dumps({"ok": False, "error": f"unknown scenario {scenario!r}"}))
    sys.exit(3)
