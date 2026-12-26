from datetime import date, timedelta

import pytest

from studypulse.database import database
from studypulse.models import WeeklyGoal
from studypulse.services import RecordNotFoundError, courses, goals, study

MON = date(2024, 2, 26)
SUN = date(2024, 3, 3)
DAY = timedelta(days=1)


@pytest.mark.parametrize("selected", [MON, date(2024, 2, 29), SUN])
def test_leap_week(selected):
    assert goals.week_bounds(selected) == (MON, SUN)


def test_year_boundary_and_unsupported_week():
    assert goals.week_bounds(date(2025, 1, 1)) == (date(2024, 12, 30), date(2025, 1, 5))
    with pytest.raises(ValueError, match="supported date range"):
        goals.week_bounds(date.max)


def test_upsert_and_delete_by_week(db, course):
    study.create_session(db, course, MON, 20)
    progress = goals.weekly_progress(db, SUN)
    assert progress.total_minutes == 20
    assert progress.completion_percentage is None
    assert progress.remaining_minutes is None
    goals.set_goal(db, MON, 60)
    assert goals.get_goal(db, SUN) == WeeklyGoal(MON, 60)
    goals.set_goal(db, SUN, 90)
    assert goals.list_goals(db) == [WeeklyGoal(MON, 90)]
    assert goals.get_goal(db, SUN + DAY) is None
    goals.delete_goal(db, SUN)
    assert goals.get_goal(db, MON) is None
    with pytest.raises(RecordNotFoundError):
        goals.delete_goal(db, MON)


@pytest.mark.parametrize(
    ("minutes", "percent", "remaining"),
    [
        (0, 0, 120),
        (90, 75, 30),
        (120, 100, 0),
        (150, 125, 0),
    ],
)
def test_progress(db, course, other, minutes, percent, remaining):
    goals.set_goal(db, MON, 120)
    study.create_session(db, course, MON - DAY, 10)
    study.create_session(db, course, SUN + DAY, 15)
    if minutes:
        study.create_session(db, course, MON, 30)
        study.create_session(db, other, SUN, minutes - 30)
    assert goals.weekly_minutes(db, MON) == minutes
    progress = goals.weekly_progress(db, SUN)
    assert progress.total_minutes == minutes
    assert progress.completion_percentage == percent
    assert progress.remaining_minutes == remaining


@pytest.mark.parametrize("target", [0, -5, 1.5, True, 2**63])
def test_invalid_target_rolls_back_related_writes(db_path, target):
    with database(db_path) as db:
        course = courses.create_course(db, "Math")
        goals.set_goal(db, MON, 60)
    with pytest.raises(ValueError, match="Weekly target"):
        with database(db_path) as db:
            goals.set_goal(db, MON, 120)
            study.create_session(db, course.id, SUN, 30)
            goals.set_goal(db, SUN + DAY, target)
    with database(db_path) as db:
        assert goals.list_goals(db) == [WeeklyGoal(MON, 60)]
        assert study.list_sessions(db) == []
