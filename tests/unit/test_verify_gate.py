"""M02: scripts/verify_gate.py reads the SonarQube quality gate without a network."""

import io
import json
import urllib.error
import urllib.parse

import pytest

from scripts import verify_gate

TOKEN = "squ_super_secret_token_value_123"


class FakeResponse(io.BytesIO):
    """Stands in for the object urlopen returns: readable and a context manager."""


@pytest.fixture
def fake_http(monkeypatch):
    """Replace urllib.request.urlopen; returns a dict the test fills and inspects."""
    state = {"result": None, "requests": []}

    def fake_urlopen(request, timeout=None):
        state["requests"].append(request)
        result = state["result"]
        if isinstance(result, BaseException):
            raise result
        return FakeResponse(json.dumps(result).encode("utf-8") if not isinstance(result, bytes) else result)

    monkeypatch.setattr(verify_gate.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.delenv("SONAR_TOKEN", raising=False)
    return state


def status(value, conditions=None):
    body = {"projectStatus": {"status": value}}
    if conditions is not None:
        body["projectStatus"]["conditions"] = conditions
    return body


def query_of(request):
    return dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(request.full_url).query))


def test_ok_exits_zero(fake_http, capsys):
    fake_http["result"] = status("OK")
    assert verify_gate.main(["--project", "p"]) == 0
    assert "passed" in capsys.readouterr().out


def test_error_exits_one_and_lists_failed_conditions(fake_http, capsys):
    fake_http["result"] = status("ERROR", [
        {"status": "ERROR", "metricKey": "new_coverage", "comparator": "LT",
         "errorThreshold": "80", "actualValue": "41.5"},
        {"status": "OK", "metricKey": "new_duplicated_lines_density", "comparator": "GT",
         "errorThreshold": "3", "actualValue": "0.0"},
        {"status": "ERROR", "metricKey": "new_reliability_rating", "comparator": "GT",
         "errorThreshold": "1", "actualValue": "3"},
    ])
    assert verify_gate.main(["--project", "p"]) == 1
    err = capsys.readouterr().err
    assert "new_coverage" in err and "41.5" in err and "80" in err
    assert "new_reliability_rating" in err
    assert "new_duplicated_lines_density" not in err


def test_none_exits_one(fake_http, capsys):
    fake_http["result"] = status("NONE")
    assert verify_gate.main(["--project", "p"]) == 1
    assert "NONE" in capsys.readouterr().err


@pytest.mark.parametrize("code", [401, 403])
def test_auth_error_is_clear_and_never_prints_token(fake_http, monkeypatch, capsys, code):
    monkeypatch.setenv("SONAR_TOKEN", TOKEN)
    fake_http["result"] = urllib.error.HTTPError(
        "https://sonarcloud.io/x", code, "Unauthorized", {}, io.BytesIO(TOKEN.encode()))
    assert verify_gate.main(["--project", "p"]) == 2
    out = capsys.readouterr()
    assert "SONAR_TOKEN" in out.err and "rejected" in out.err
    assert TOKEN not in out.out + out.err
    # The token is still sent, as a bearer header.
    assert fake_http["requests"][0].get_header("Authorization") == f"Bearer {TOKEN}"


def test_auth_error_without_token_says_missing(fake_http, capsys):
    fake_http["result"] = urllib.error.HTTPError("https://sonarcloud.io/x", 401, "Unauthorized", {}, None)
    assert verify_gate.main(["--project", "p"]) == 2
    assert "missing" in capsys.readouterr().err
    assert fake_http["requests"][0].get_header("Authorization") is None


def test_url_error_exits_two_with_one_line(fake_http, capsys):
    fake_http["result"] = urllib.error.URLError("Name or service not known")
    assert verify_gate.main(["--project", "p"]) == 2
    out = capsys.readouterr()
    assert out.err.strip().count("\n") == 0
    assert "Network error" in out.err and "Traceback" not in out.err


def test_timeout_exits_two(fake_http, capsys):
    fake_http["result"] = TimeoutError("timed out")
    assert verify_gate.main(["--project", "p"]) == 2


def test_pr_builds_pull_request_query(fake_http):
    fake_http["result"] = status("OK")
    verify_gate.main(["--project", "my_proj", "--pr", "42"])
    assert query_of(fake_http["requests"][0]) == {"projectKey": "my_proj", "pullRequest": "42"}


def test_branch_defaults_to_main(fake_http):
    fake_http["result"] = status("OK")
    verify_gate.main(["--project", "my_proj"])
    assert query_of(fake_http["requests"][0]) == {"projectKey": "my_proj", "branch": "main"}


def test_explicit_branch(fake_http):
    fake_http["result"] = status("OK")
    verify_gate.main(["--project", "my_proj", "--branch", "feature/x"])
    assert query_of(fake_http["requests"][0]) == {"projectKey": "my_proj", "branch": "feature/x"}


def test_branch_and_pr_are_mutually_exclusive():
    with pytest.raises(SystemExit):
        verify_gate.parse_args(["--project", "p", "--branch", "b", "--pr", "1"])


def test_handle_response_rejects_non_json():
    code, lines = verify_gate.handle_response(io.BytesIO(b"<html>oops</html>"))
    assert code == 2 and "not JSON" in lines[0]


def test_handle_response_rejects_missing_status():
    code, _ = verify_gate.handle_response(io.BytesIO(b'{"errors": []}'))
    assert code == 2
