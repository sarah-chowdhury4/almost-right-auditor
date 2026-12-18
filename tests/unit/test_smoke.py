"""M01: the package imports and its version matches pyproject.toml."""

import tomllib

import auditor


def test_package_imports_with_version():
    assert isinstance(auditor.__version__, str) and auditor.__version__


def test_version_matches_pyproject(repo_root):
    meta = tomllib.loads((repo_root / "pyproject.toml").read_text(encoding="utf-8"))
    assert auditor.__version__ == meta["project"]["version"]


def test_licence_present(repo_root):
    # Rule 4: the repo must carry an open-source licence.
    assert "MIT License" in (repo_root / "LICENSE").read_text(encoding="utf-8")
