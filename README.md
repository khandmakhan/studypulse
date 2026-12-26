# StudyPulse

StudyPulse is a planned local web app for university students who want to see
what is due next and how their study time compares with their weekly goals.
It is an individual open-source software development course project at USTB.

**Stage 2 · Planning and documentation**

The repository contains a Python package scaffold and a greeting entry point.
No student-facing features or database have been implemented.

## Planned features

- Manage courses, filter assignments by priority and status, and spot overdue work.
- Track exam countdowns and preparation status.
- Log study sessions by subject and compare weekly totals with a personal goal.
- Review deadlines, completion rates and study statistics on a dashboard.
- Explore weekly activity and time by subject, then export records to CSV.

See the [requirements and acceptance criteria](docs/requirements.md) for details.

## Proposed technology stack

| Purpose | Tools |
| --- | --- |
| Language and project management | Python 3.14, uv |
| Local web interface and storage | Streamlit, SQLite |
| Analysis and charts | Pandas, Plotly |
| Testing and coverage | pytest, pytest-cov |
| Code quality and automation | Ruff, pre-commit, GitHub Actions |

## License

StudyPulse is released under the [MIT License](LICENSE).
