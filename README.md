# Almost-Right Auditor

An overnight crew of AI agents for the Night Shift hackathon. Tirion writes features by day. Overnight, Omega agents mutation-test that AI-written code, add the tests it was missing, fix the bugs those tests expose, and merge only when the SonarQube quality gate passes.

> Work in progress. This README grows with each build module.

## Status

| Module | What | State |
| --- | --- | --- |
| M01 | Repo skeleton and test harness | Done |
| M02 | CI and SonarQube gate | In progress |

## Run the tests

Needs Python 3.12+ and Node.js 22.18+.

**Windows (PowerShell)**

```powershell
python -m venv ..\.venv
..\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
npm install
python -m pytest -m "not live"
npm test
```

**macOS / Linux**

```bash
python3 -m venv ../.venv
source ../.venv/bin/activate
pip install -e ".[dev]"
npm install
python -m pytest -m "not live"
npm test
```

Test layers: unit and contract tests run everywhere; `-m e2e` runs the whole crew on the toy target with stubbed tools; `-m live` makes real calls to SonarQube, Tirion or GitHub and is run by hand only.

## AI tools used

Tirion is the main tool used to build this project. Other AI tools, as the rules require:

- Claude Code: scaffolded M01 (repo skeleton and test harness).

## Licence

MIT, see [LICENSE](LICENSE).
