# StudyPulse contributor guide

StudyPulse is a local, single-student academic organizer developed as an
individual USTB open-source software development project. Check
[requirements](docs/requirements.md) for the original acceptance criteria
and [README](README.md) for current behavior.

## Set up and run

From the repository root with uv and Git installed, run

```sh
uv python install 3.14
uv sync --locked --dev
uv run studypulse
```

Open the printed local URL. Use `uv run studypulse --server.port=8502` to
change the port. Stop with Ctrl+C. For Wheel installation, follow the README
and invoke `studypulse` from the desired working directory.

## Architecture

Under `src/studypulse/`, preserve these responsibilities.

- `__init__.py` provides `studypulse:main`, which starts Streamlit on
  loopback and forwards CLI flags. `app.py` routes the eight sidebar pages.
- `ui/records.py` handles courses, assignments, exams and sessions.
  `ui/reports.py` renders the dashboard, goals and Plotly analytics.
  `ui/downloads.py` provides CSV downloads. `ui/common.py` resolves the
  database path, wraps service calls and displays errors and save notices.
- `models.py` defines records and enums. `services/` validates input,
  coordinates changes and computes deadlines, countdowns and goal progress.
  Keep business rules independent of Streamlit. Use local calendar dates
  and Monday–Sunday weeks.
- `database/` owns the schema, foreign keys, transactions and parameterized
  queries. Validate before writes and let failures escape the transaction
  so it rolls back. Give users actionable errors without exposing paths.
- `analytics/` aggregates study time with Pandas. `exports/` serializes
  UTF-8 CSV with stable headers. Keep both usable without a running app.

## Data and change safety

- Keep records local. The default is `studypulse.sqlite3` in the process
  working directory. Set `STUDYPULSE_DB` to a dedicated scratch file for
  manual checks. Never test against personal records.
- Keep databases, sidecars, personal exports, secrets, virtual environments,
  caches and generated archives out of Git. Inspect `git status --short`
  and `git diff --cached` before committing. Custom filenames may bypass ignores.
- Stay within the requested scope. Preserve existing records and relationships
  when changing storage. Document any migration and test it on synthetic data.
- Use type hints, focused functions and meaningful names. Document contracts
  and unusual edge cases. Update tests and user documentation alongside changes.
  Refresh `uv.lock` with `uv lock` when dependency changes require it.
- Preserve genuine history. Report only checks actually performed. Obtain
  explicit owner approval before committing, pushing or publishing.

## Verify changes

```sh
uv run ruff check .
uv run ruff format --check .
uv run pre-commit install
uv run pre-commit run --all-files
uv run pytest
uv run pytest --cov=studypulse --cov-branch --cov-report=term-missing
uv build
```

Ruff targets `py314` with line length 88 and lint groups `E4`, `E7`, `E9`,
`F` and `I`. Install hooks once per checkout. Both local Python hooks
run Ruff through `uv run --locked` and check without rewriting files.

Cover normal, boundary and invalid inputs. Use fixed reference dates,
synthetic records and a fresh temporary database per storage test. Keep tests
order-independent. Exercise changed page flows with Streamlit AppTest.

On pushes and pull requests, `.github/workflows/ci.yml` uses Ubuntu and
Python 3.14 for locked sync, Ruff, pytest with branch coverage and package
builds. It checks exact archive contents and the console entry point before
uploading `studypulse-distributions`. Keep those checks aligned with intended
package changes. Inspect both archives in `dist/` for modules, license,
metadata and accidental private files. Verify installation separately in a
clean environment outside the checkout before claiming Wheel installation works.
