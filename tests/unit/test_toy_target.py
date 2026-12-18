"""M01: the toy target is a sane fixture: its own tests run on their own and pass."""

import subprocess
import sys


def run_toy_tests(toy_target):
    return subprocess.run(
        [sys.executable, "-m", "pytest"],
        cwd=toy_target,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_toy_target_tests_pass(toy_target):
    result = run_toy_tests(toy_target)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "3 passed" in result.stdout


def test_toy_target_is_not_collected_by_our_suite(repo_root):
    # If our suite collected the toy tests, `from calc import ...` would break imports.
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert "toy_pkg" not in result.stdout


def test_toy_target_leaves_gaps_for_mutants(toy_target):
    # The weak tests must never check error paths, or Cosmic Ray would find no survivors.
    tests = (toy_target / "test_calc.py").read_text(encoding="utf-8")
    assert "ValueError" not in tests
    assert "pytest.raises" not in tests
