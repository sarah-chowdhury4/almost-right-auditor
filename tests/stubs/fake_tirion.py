"""Stand-in for `tirion --prompt ... --json` in tests. Scenarios grow in M14."""

from _stub import record, run_common

if __name__ == "__main__":
    scenario = record("tirion")
    run_common(scenario, {"ok": True, "files_changed": []})
