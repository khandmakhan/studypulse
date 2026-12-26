# StudyPulse contributor guide

StudyPulse is an individual USTB open-source software development course project.
Build a local web app for university students to organize courses, assignments
and exams, record study time and review weekly goals. Keep personal records local.
Use [the requirements](docs/requirements.md) to check scope and acceptance criteria.

## Workflow

- Complete only the requested development stage. Leave later features and tooling
  for their own stages. Stage 2 covers planning and documentation only.
- Preserve genuine incremental Git history. Never fabricate test results,
  development evidence or backdated work. Report what was actually checked.
- Obtain explicit project owner approval before creating commits or pushing changes.
- Never commit databases containing personal data, secrets, virtual environments
  or caches. Inspect staged changes for sensitive content.

## Planned implementation

- Use Python 3.14 and uv. Keep Streamlit pages focused on input and presentation.
- Isolate SQLite operations in the database layer. Put validation, date rules
  and progress calculations in business logic. Use Pandas for analytics and
  Plotly for charts. Keep business rules independent of Streamlit.
- Use type hints, meaningful names and focused functions. Add docstrings where
  contracts, assumptions or edge cases need explanation.
- Validate inputs before writes. Use parameterized queries and transactions.
  Handle expected failures with actionable messages and preserve existing data.

## Quality checks for later stages

Use pytest and pytest-cov for testing and coverage, Ruff for linting and
formatting, pre-commit for local checks and GitHub Actions for continuous
integration. Test normal cases, boundaries and invalid inputs. Keep tests
independent and reproducible with fixed dates, synthetic data and a fresh
temporary database per database test. Never rely on test order or personal files.
