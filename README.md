# StudyPulse

[![StudyPulse CI](https://github.com/khandmakhan/studypulse/actions/workflows/ci.yml/badge.svg)](https://github.com/khandmakhan/studypulse/actions/workflows/ci.yml)

StudyPulse is a local web app for university students managing coursework,
exams and study time. Open the dashboard before class to check deadlines,
log a study session afterward, then review how much time each course received
at the end of the week.

Developed as an individual open-source software development project at USTB,
StudyPulse uses Python, Streamlit and SQLite. Pandas aggregates study records
and Plotly renders interactive charts. No account or database server is required.

## Run from source

Use [uv](https://docs.astral.sh/uv/), Git, a browser and a writable local
folder. The package requires Python 3.14 or newer. The repository and CI use
3.14. Allow internet access for the initial downloads.

```sh
git clone https://github.com/khandmakhan/studypulse.git
cd studypulse
uv python install 3.14
uv sync --locked --dev
uv run studypulse
```

Open the address printed by Streamlit, normally [localhost:8501](http://127.0.0.1:8501).
The launcher binds to 127.0.0.1 and leaves the browser launch to you.
Use `uv run studypulse --server.port=8502` if the port is busy.
Press Ctrl+C in the terminal to stop the server.

## Install from a Wheel

With uv installed, copy the built Wheel into a writable folder outside the
checkout. From that folder, install the app in an isolated tool environment
and launch it from a directory on your machine where you want to keep data.

```sh
uv tool install --python 3.14 ./studypulse-0.1.0-py3-none-any.whl
studypulse
```

If the command is missing from PATH, run `uv tool update-shell` and reopen
the terminal. The Wheel declares dependencies that uv resolves at installation.
Use the repository setup above to reproduce the locked dependency versions.
The repository's Streamlit theme and usage statistics settings live in
`.streamlit/config.toml` and are separate from the Wheel.

## Storage and privacy

StudyPulse creates **studypulse.sqlite3 in the working directory** on first
database access. Starting in a different folder can open a new database.
To keep using the same file across launches, set `STUDYPULSE_DB` to an
absolute file path before starting the app. Choose an existing writable
parent folder. For example, in PowerShell from the checkout, run

```powershell
$env:STUDYPULSE_DB = Join-Path $HOME "study-private.sqlite3"
uv run studypulse
```

On macOS or Linux, use `export STUDYPULSE_DB="$HOME/study-private.sqlite3"`.
Changing the path selects another database and leaves the old file in place.
Keep databases and downloaded CSV files private. Stop the app before copying
the database for backup.

## Explore the eight pages

Select a page under **Workspace** in the sidebar.

| Page | What you can do |
| --- | --- |
| Dashboard | Check overdue work, upcoming deadlines and exams, assignment completion, weekly minutes and goal progress. |
| Courses | Create or rename a course. Deletion requires confirmation and is blocked while records refer to the course. |
| Assignments | Set a due date, priority and status. Combine filters by course, priority, status and overdue work. Unfinished work due today is still on time. |
| Exams | Track preparation and see days remaining, today's exams and past dates. |
| Study Sessions | Log positive whole minutes for a course on or before today. Filter by course and date range. |
| Weekly Goals | Set or revise one target across all courses for a Monday–Sunday week. Progress can exceed 100%. |
| Analytics | Compare daily minutes and each course's share of the selected week using charts and tables. |
| Data Export | Download courses, assignments, exams, sessions and goals as separate UTF-8 CSV files with headers. |

## Example — reach 75% of a weekly goal

Start with a fresh database so other sessions cannot affect the total.
From the checkout, this PowerShell example selects a unique file for the demo.

```powershell
$env:STUDYPULSE_DB = Join-Path $HOME "study-demo-$([guid]::NewGuid()).sqlite3"
uv run studypulse
```

1. In **Courses**, enter **Mathematics** and click **Create course**.
2. In **Assignments**, enter **Chapter 3 exercises** for Mathematics.
   Choose today, medium priority and pending status. Click **Save assignment**.
3. In **Study Sessions**, choose Mathematics and today's date. Enter **90**
   minutes and click **Save session** once.
4. In **Weekly Goals**, select today, enter **120** minutes and click **Save goal**.
5. Check **Completion** for **75.0%** (90 ÷ 120 × 100) and **Remaining (min)**
   for **30**. The **Dashboard** should show 90 minutes this week and the
   same goal percentage. The assignment remains pending until you edit its status.

Stop the demo and close that terminal to discard the temporary environment
setting. The demo database stays on disk.

## Repository layout

```text
src/studypulse/
  __init__.py       Console launcher
  app.py            Sidebar navigation
  models.py         Record types and statuses
  ui/               Forms, reports and downloads
  services/         Validation and academic rules
  database/         SQLite schema, queries and transactions
  analytics/        Weekly and course summaries
  exports/          CSV serialization
tests/              pytest suite including Streamlit AppTest
docs/requirements.md  Original scope and acceptance criteria
.github/workflows/ci.yml  GitHub Actions checks and builds
pyproject.toml      Package, dependencies and Ruff settings
uv.lock             Locked dependency resolution
```

## Development and verification

After syncing the development environment, run these from the repository root.
The install command enables the Git hooks for this checkout.

```sh
uv run pre-commit install
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
uv run pytest
uv run pytest --cov=studypulse --cov-branch --cov-report=term-missing
```

The verified baseline for 0.1.0 is **73 passing tests**, **99.55% statement
coverage** and **99.07% branch coverage**. The terminal report combines
statements and branches. For separate counts, add `--cov-report=json` and
inspect the totals in `coverage.json`.

On pushes and pull requests, [StudyPulse CI](.github/workflows/ci.yml) runs
on Ubuntu with Python 3.14. It syncs locked dependencies, runs both Ruff
checks and pytest with coverage, builds the packages, checks archive contents
and launcher metadata, then uploads the **studypulse-distributions** artifact.

## Build and distribute

Run `uv build` at the repository root. The uv_build backend produces

- `dist/studypulse-0.1.0-py3-none-any.whl` for installation
- `dist/studypulse-0.1.0.tar.gz` for rebuilding from source

Share the checked archives directly or download them from a successful
workflow run. Neither build path publishes to PyPI. Use the repository
for tests, contributor tooling and the lockfile.

## Limitations and future work

StudyPulse is designed for one student on one device. It has no account
management, cross-device sync or CSV import. Keep the server on loopback.
Study time is entered manually. A Pomodoro timer, GPA calculator and
bilingual interface are possible future additions.

## License

Released under the [MIT License](LICENSE). Copyright © 2026 khandmakhan.
