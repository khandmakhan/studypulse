"""Weekly targets and progress across all courses."""

from dataclasses import dataclass
from datetime import date, timedelta
from sqlite3 import Connection

from studypulse.database import study
from studypulse.models import WeeklyGoal

from . import RecordNotFoundError
from .validation import calendar_date, positive_integer


@dataclass(frozen=True)
class WeeklyProgress:
    """Goal-dependent values are absent until a target is saved."""

    week_start: date
    week_end: date
    total_minutes: int
    target_minutes: int | None

    @property
    def completion_percentage(self) -> float | None:
        if self.target_minutes is None:
            return None
        return self.total_minutes * 100 / self.target_minutes

    @property
    def remaining_minutes(self) -> int | None:
        if self.target_minutes is None:
            return None
        return max(0, self.target_minutes - self.total_minutes)


def week_bounds(selected_date: date) -> tuple[date, date]:
    """Find the inclusive Monday and Sunday containing the selected date."""
    day = calendar_date(selected_date, "Selected date")
    monday = day - timedelta(days=day.weekday())
    try:
        return monday, monday + timedelta(days=6)
    except OverflowError as error:
        raise ValueError(
            "Select a week ending within the supported date range."
        ) from error


def set_goal(db: Connection, selected_date: date, target_minutes: int) -> WeeklyGoal:
    """Create or replace the target for the selected week."""
    monday, _ = week_bounds(selected_date)
    goal = WeeklyGoal(
        monday, positive_integer(target_minutes, "Weekly target in minutes")
    )
    study.save_goal(db, goal)
    return goal


def get_goal(db: Connection, selected_date: date) -> WeeklyGoal | None:
    monday, _ = week_bounds(selected_date)
    return study.find_goal(db, monday)


def list_goals(db: Connection) -> list[WeeklyGoal]:
    return study.goals(db)


def delete_goal(db: Connection, selected_date: date) -> None:
    monday, _ = week_bounds(selected_date)
    if not study.delete_goal(db, monday):
        raise RecordNotFoundError(f"No goal set for the week starting {monday}.")


def weekly_minutes(db: Connection, selected_date: date) -> int:
    return study.total_minutes(db, *week_bounds(selected_date))


def weekly_progress(db: Connection, selected_date: date) -> WeeklyProgress:
    monday, sunday = week_bounds(selected_date)
    goal = study.find_goal(db, monday)
    total = study.total_minutes(db, monday, sunday)
    return WeeklyProgress(monday, sunday, total, goal.target_minutes if goal else None)
