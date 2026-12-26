"""Tabular summaries independent of Streamlit."""

from datetime import date

import pandas as pd

from studypulse.models import Assignment, AssignmentStatus, StudySession
from studypulse.services.goals import week_bounds


def daily_minutes(sessions: list[StudySession], selected: date) -> pd.DataFrame:
    monday, sunday = week_bounds(selected)
    days = pd.date_range(monday, sunday).date
    data = pd.DataFrame([(s.study_date, s.duration_minutes) for s in sessions],
                        columns=["Date", "Minutes"])
    totals = data.groupby("Date")["Minutes"].sum().reindex(days, fill_value=0)
    return totals.reset_index()


def by_course(sessions: list[StudySession], names: dict[int, str]) -> pd.DataFrame:
    """Group by ID so two identically named courses remain distinct."""
    data = pd.DataFrame([(s.course_id, s.duration_minutes) for s in sessions],
                        columns=["ID", "Minutes"])
    totals = data.groupby("ID", as_index=False)["Minutes"].sum()
    totals["Course"] = [f"{names[key]} · #{key}" for key in totals["ID"]]
    total = totals["Minutes"].sum()
    totals["Share (%)"] = totals["Minutes"] * 100.0 / total if total else 0.0
    return totals.sort_values("Minutes", ascending=False)


def completion(items: list[Assignment]) -> tuple[int, int, float | None]:
    statuses = pd.Series([item.status.value for item in items], dtype="str")
    done = int(statuses.eq(AssignmentStatus.COMPLETED.value).sum())
    return done, len(items), 100 * done / len(items) if items else None
