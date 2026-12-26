from datetime import date, timedelta

from studypulse.analytics import by_course, completion, daily_minutes
from studypulse.models import StudySession
from studypulse.services.assignments import create_assignment

MON = date(2024, 1, 1)


def test_daily_totals_and_outside_week():
    days = [MON + timedelta(days=i) for i in range(7)]
    sessions = [
        StudySession(1, date(2023, 12, 31), 50),
        StudySession(1, MON, 25),
        StudySession(2, MON, 35),
        StudySession(1, days[-1], 10),
        StudySession(2, date(2024, 1, 8), 90),
    ]
    data = daily_minutes(sessions, days[3])
    assert data["Date"].tolist() == days
    assert data["Minutes"].tolist() == [60, 0, 0, 0, 0, 0, 10]


def test_same_name_courses_have_separate_shares():
    sessions = [
        StudySession(1, MON, 10),
        StudySession(2, MON, 90),
        StudySession(1, MON, 20),
    ]
    data = by_course(sessions, {1: "Math", 2: "Math"})
    assert data.to_dict("records") == [
        {"ID": 2, "Course": "Math · #2", "Minutes": 90, "Share (%)": 75},
        {"ID": 1, "Course": "Math · #1", "Minutes": 30, "Share (%)": 25},
    ]


def test_completion(db, course):
    statuses = ["completed", "pending", "in progress", "completed", "pending"]
    tasks = [
        create_assignment(db, course, str(i), MON, "low", status)
        for i, status in enumerate(statuses)
    ]
    assert completion(tasks) == (2, 5, 40)


def test_empty_reports():
    assert completion([]) == (0, 0, None)
    assert by_course([], {}).empty
    assert daily_minutes([], MON)["Minutes"].tolist() == [0] * 7
