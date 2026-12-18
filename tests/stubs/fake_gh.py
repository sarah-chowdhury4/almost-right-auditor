"""Stand-in for the GitHub CLI `gh` in tests. Scenarios grow in M17."""

from _stub import record, run_common

if __name__ == "__main__":
    scenario = record("gh")
    run_common(scenario, {"ok": True})
