"""Shared pytest fixtures for every module's tests."""

import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = REPO_ROOT / "tests"


@pytest.fixture
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture
def toy_target() -> Path:
    """Path to the small, weakly tested Python package used as a practice target."""
    return TESTS_DIR / "fixtures" / "toy_pkg"


class Stubs:
    """Builds commands for the fake tools and reads back what they were called with."""

    def __init__(self, calls_file: Path, monkeypatch: pytest.MonkeyPatch):
        self.calls_file = calls_file
        self._mp = monkeypatch
        monkeypatch.setenv("STUB_CALLS", str(calls_file))
        monkeypatch.setenv("STUB_SCENARIO", "pass")

    @staticmethod
    def cmd(name: str) -> list[str]:
        """Command list for a stub, e.g. cmd("tirion") -> [python, .../fake_tirion.py]."""
        return [sys.executable, str(TESTS_DIR / "stubs" / f"fake_{name}.py")]

    def scenario(self, name: str) -> None:
        self._mp.setenv("STUB_SCENARIO", name)

    def calls(self) -> list[dict]:
        if not self.calls_file.exists():
            return []
        lines = self.calls_file.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines if line.strip()]


@pytest.fixture
def stubs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Stubs:
    return Stubs(tmp_path / "STUB_CALLS.jsonl", monkeypatch)
