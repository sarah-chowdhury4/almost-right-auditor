"""M01: the fake tools behave as later modules' tests expect."""

import json
import subprocess

import pytest


@pytest.mark.parametrize("tool", ["tirion", "gh"])
def test_stub_pass_prints_json_and_records_call(stubs, tool):
    result = subprocess.run(stubs.cmd(tool) + ["--prompt", "hi", "--json"],
                            capture_output=True, text=True, timeout=30)
    assert result.returncode == 0
    assert json.loads(result.stdout)["ok"] is True
    assert stubs.calls() == [{"tool": tool, "args": ["--prompt", "hi", "--json"]}]


def test_stub_fail_exits_non_zero(stubs):
    stubs.scenario("fail")
    result = subprocess.run(stubs.cmd("tirion"), capture_output=True, text=True, timeout=30)
    assert result.returncode == 1
    assert json.loads(result.stdout)["ok"] is False


def test_stub_garbage_is_not_json(stubs):
    stubs.scenario("garbage")
    result = subprocess.run(stubs.cmd("tirion"), capture_output=True, text=True, timeout=30)
    with pytest.raises(json.JSONDecodeError):
        json.loads(result.stdout)


def test_stub_hang_can_be_timed_out(stubs):
    stubs.scenario("hang")
    with pytest.raises(subprocess.TimeoutExpired):
        subprocess.run(stubs.cmd("tirion"), capture_output=True, text=True, timeout=2)


def test_unknown_scenario_is_reported(stubs):
    stubs.scenario("nope")
    result = subprocess.run(stubs.cmd("gh"), capture_output=True, text=True, timeout=30)
    assert result.returncode == 3
    assert "unknown scenario" in result.stdout
