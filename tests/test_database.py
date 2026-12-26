import sqlite3
from datetime import date

import pytest

from studypulse.database import database, insert
from studypulse.models import Course, StudySession, WeeklyGoal
from studypulse.services import courses


def test_initialize_commit_close_and_reopen(db_path):
    with database(db_path) as db:
        tables = db.execute("SELECT name FROM sqlite_schema WHERE type='table'")
        assert {row[0] for row in tables} == {
            "courses",
            "assignments",
            "exams",
            "study_sessions",
            "weekly_goals",
        }
        saved = courses.create_course(db, "O'Brien")
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        db.execute("SELECT 1")
    with database(db_path) as reopened:
        assert courses.list_courses(reopened) == [saved]
        assert reopened.execute("PRAGMA foreign_keys").fetchone() == (1,)


def test_failed_transaction_closes_and_discards_writes(db_path):
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        with database(db_path) as db:
            insert(db, Course("Temporary"))
            insert(db, StudySession(999, date(2024, 1, 1), 10))
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        db.execute("SELECT 1")
    with database(db_path) as reopened:
        assert courses.list_courses(reopened) == []


def test_restrict_delete_and_future_update(db, course):
    insert(db, StudySession(course, date(2024, 1, 1), 30))
    with pytest.raises(sqlite3.IntegrityError, match="FOREIGN KEY"):
        db.execute("DELETE FROM courses WHERE id=?", (course,))
    with pytest.raises(sqlite3.IntegrityError, match="future"):
        db.execute("UPDATE study_sessions SET study_date='9999-12-31'")
    assert db.execute("SELECT study_date FROM study_sessions").fetchone() == (
        "2024-01-01",
    )


@pytest.mark.parametrize(
    "statement",
    [
        "INSERT INTO courses(name) VALUES ('  ')",
        "INSERT INTO assignments VALUES(NULL,1,'A','2023-02-29','low','pending')",
        "INSERT INTO assignments VALUES(NULL,1,'A','2024-02-29','urgent','pending')",
        "INSERT INTO exams VALUES(NULL,1,'B','2024-01-01','unknown')",
        "INSERT INTO study_sessions VALUES(NULL,1,'2024-01-01',0)",
        "INSERT INTO study_sessions VALUES(NULL,1,'2024-01-01',1.5)",
        "INSERT INTO study_sessions VALUES(NULL,1,'9999-12-31',10)",
        "INSERT INTO weekly_goals VALUES('2024-01-02',60)",
        "INSERT INTO weekly_goals VALUES('2024-01-01',-1)",
    ],
)
def test_schema_rejects_invalid_rows(db, statement):
    db.execute("INSERT INTO courses VALUES(1,'Math')")
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(statement)


def test_insert_rejects_explicit_id_and_duplicate_week(db):
    with pytest.raises(ValueError, match="unset ID"):
        insert(db, Course("Math", 1))
    goal = WeeklyGoal(date(2024, 1, 1), 60)
    insert(db, goal)
    with pytest.raises(sqlite3.IntegrityError, match="UNIQUE"):
        insert(db, goal)
