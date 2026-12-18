"""Check a project's SonarQube Cloud quality gate status.

Standard library only. Exit codes:
  0  quality gate passed (status OK)
  1  quality gate failed (status ERROR) or not computed (status NONE)
  2  status could not be read: network error, bad token, HTTP error or bad response

The token comes from the SONAR_TOKEN environment variable when set; public projects
work without one. The token is never printed.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API_URL = "https://sonarcloud.io/api/qualitygates/project_status"
TIMEOUT_SECONDS = 30

EXIT_OK = 0
EXIT_GATE_FAILED = 1
EXIT_UNAVAILABLE = 2


def build_url(project: str, branch: str | None = None, pr: str | None = None) -> str:
    """URL for the project_status call; a pull request wins over a branch."""
    params = {"projectKey": project}
    if pr is not None:
        params["pullRequest"] = pr
    else:
        params["branch"] = branch or "main"
    return f"{API_URL}?{urllib.parse.urlencode(params)}"


def build_request(url: str, token: str | None) -> urllib.request.Request:
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.Request(url, headers=headers)


def format_condition(cond: dict) -> str:
    metric = cond.get("metricKey", "?")
    actual = cond.get("actualValue", "?")
    comparator = cond.get("comparator", "")
    threshold = cond.get("errorThreshold", "?")
    return f"  - {metric}: actual {actual}, required not {comparator} {threshold}".rstrip()


def evaluate(payload: dict) -> tuple[int, list[str]]:
    """Turn a decoded project_status payload into (exit code, lines to print)."""
    project_status = payload.get("projectStatus")
    if not isinstance(project_status, dict) or "status" not in project_status:
        return EXIT_UNAVAILABLE, ["Unexpected response from SonarQube: no projectStatus.status."]

    status = project_status["status"]
    if status == "OK":
        return EXIT_OK, ["Quality gate passed (OK)."]
    if status == "NONE":
        return EXIT_GATE_FAILED, ["Quality gate status is NONE: no gate has been computed "
                                  "for this branch or pull request yet."]

    lines = [f"Quality gate failed ({status})."]
    failed = [c for c in project_status.get("conditions") or [] if c.get("status") == "ERROR"]
    if failed:
        lines.append("Failed conditions:")
        lines.extend(format_condition(c) for c in failed)
    return EXIT_GATE_FAILED, lines


def handle_response(response) -> tuple[int, list[str]]:
    """Read an HTTP response (anything with .read()) and evaluate its JSON body."""
    try:
        payload = json.loads(response.read().decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return EXIT_UNAVAILABLE, ["Unexpected response from SonarQube: body is not JSON."]
    if not isinstance(payload, dict):
        return EXIT_UNAVAILABLE, ["Unexpected response from SonarQube: body is not a JSON object."]
    return evaluate(payload)


def handle_http_error(code: int, has_token: bool) -> tuple[int, list[str]]:
    """Message for an HTTP error status; never includes the token."""
    if code in (401, 403):
        if has_token:
            hint = "SONAR_TOKEN was rejected: it is wrong, expired or lacks access to this project."
        else:
            hint = "SONAR_TOKEN is missing and this project is not public: set SONAR_TOKEN."
        return EXIT_UNAVAILABLE, [f"HTTP {code} from SonarQube. {hint}"]
    if code == 404:
        return EXIT_UNAVAILABLE, ["HTTP 404 from SonarQube: project, branch or pull request not found."]
    return EXIT_UNAVAILABLE, [f"HTTP {code} from SonarQube."]


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check a SonarQube Cloud quality gate.")
    parser.add_argument("--project", required=True, help="SonarQube project key")
    target = parser.add_mutually_exclusive_group()
    target.add_argument("--branch", default=None, help="branch name (default: main)")
    target.add_argument("--pr", default=None, help="pull request number")
    return parser.parse_args(argv)


def check(project: str, branch: str | None, pr: str | None, token: str | None) -> tuple[int, list[str]]:
    request = build_request(build_url(project, branch, pr), token)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return handle_response(response)
    except urllib.error.HTTPError as exc:
        return handle_http_error(exc.code, bool(token))
    except urllib.error.URLError as exc:
        return EXIT_UNAVAILABLE, [f"Network error reaching SonarQube: {exc.reason}"]
    except (TimeoutError, OSError) as exc:
        return EXIT_UNAVAILABLE, [f"Network error reaching SonarQube: {exc}"]


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    token = os.environ.get("SONAR_TOKEN") or None
    code, lines = check(args.project, args.branch, args.pr, token)
    stream = sys.stdout if code == EXIT_OK else sys.stderr
    for line in lines:
        if token:
            line = line.replace(token, "***")
        print(line, file=stream)
    return code


if __name__ == "__main__":
    sys.exit(main())
