"""SQLite transaction boundary and parameterized record insertion."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

from studypulse.models import Assignment, Course, Exam, StudySession, WeeklyGoal

from .schema import SCHEMA


@contextmanager
def database(path: str | Path) -> Iterator[sqlite3.Connection]:
    """Initialize the schema, commit on success, roll back on error and close.

    Let exceptions escape the block to undo the entire transaction.
    """
    with closing(sqlite3.connect(path, autocommit=True)) as connection:
        # SQLite ignores changes to foreign_keys inside an open transaction.
        connection.execute("PRAGMA foreign_keys = ON")
        if connection.execute("PRAGMA foreign_keys").fetchone() != (1,):
            raise sqlite3.OperationalError("Foreign key enforcement unavailable")
        connection.autocommit = False
        with connection:
            for statement in SCHEMA:
                connection.execute(statement)
        with connection:
            yield connection


def insert(
    connection: sqlite3.Connection,
    record: Course | Assignment | Exam | StudySession | WeeklyGoal,
) -> None:
    """Insert a new record without committing the caller's transaction."""
    if isinstance(record, WeeklyGoal):
        connection.execute(
            "INSERT INTO weekly_goals (week_start, target_minutes) VALUES (?, ?)",
            (record.week_start.isoformat(), record.target_minutes),
        )
        return
    if record.id is not None:
        raise ValueError("New records must have an unset ID")
    if isinstance(record, Course):
        connection.execute(
            "INSERT INTO courses (name) VALUES (?)", (record.name.strip(),)
        )
    elif isinstance(record, Assignment):
        connection.execute(
            """INSERT INTO assignments (course_id, title, due_date, priority, status)
               VALUES (?, ?, ?, ?, ?)""",
            (
                record.course_id,
                record.title.strip(),
                record.due_date.isoformat(),
                record.priority,
                record.status,
            ),
        )
    elif isinstance(record, Exam):
        connection.execute(
            """INSERT INTO exams (course_id, name, exam_date, preparation_status)
               VALUES (?, ?, ?, ?)""",
            (
                record.course_id,
                record.name.strip(),
                record.exam_date.isoformat(),
                record.preparation_status,
            ),
        )
    else:
        connection.execute(
            """INSERT INTO study_sessions (course_id, study_date, duration_minutes)
               VALUES (?, ?, ?)""",
            (record.course_id, record.study_date.isoformat(), record.duration_minutes),
        )
