"""Study records and weekly targets in the caller's transaction."""

from datetime import date
from sqlite3 import Connection

from studypulse.models import StudySession, WeeklyGoal

from . import insert

_SESSIONS = "SELECT course_id, study_date, duration_minutes, id FROM study_sessions"


def add_session(db: Connection, session: StudySession) -> int:
    insert(db, session)
    return db.execute("SELECT last_insert_rowid()").fetchone()[0]


def _session(row: tuple) -> StudySession:
    course, day, minutes, key = row
    return StudySession(course, date.fromisoformat(day), minutes, key)


def find_session(db: Connection, session_id: int) -> StudySession | None:
    row = db.execute(_SESSIONS + " WHERE id=?", (session_id,)).fetchone()
    return _session(row) if row else None


def sessions(
    db: Connection,
    course_id: int | None,
    start: date | None,
    end: date | None,
) -> list[StudySession]:
    rows = db.execute(
        _SESSIONS
        + """
        WHERE (?1 IS NULL OR course_id=?1)
          AND (?2 IS NULL OR study_date>=?2)
          AND (?3 IS NULL OR study_date<=?3)
        ORDER BY study_date, id""",
        (
            course_id,
            start.isoformat() if start else None,
            end.isoformat() if end else None,
        ),
    )
    return [_session(row) for row in rows]


def update_session(db: Connection, session: StudySession) -> None:
    db.execute(
        "UPDATE study_sessions SET course_id=?, study_date=?, duration_minutes=? WHERE id=?",
        (
            session.course_id,
            session.study_date.isoformat(),
            session.duration_minutes,
            session.id,
        ),
    )


def delete_session(db: Connection, session_id: int) -> None:
    db.execute("DELETE FROM study_sessions WHERE id=?", (session_id,))


def total_minutes(db: Connection, start: date, end: date) -> int:
    rows = db.execute(
        "SELECT duration_minutes FROM study_sessions WHERE study_date BETWEEN ? AND ?",
        (start.isoformat(), end.isoformat()),
    )
    # Python integers keep the sum exact even beyond SQLite's integer range.
    return sum(row[0] for row in rows)


def save_goal(db: Connection, goal: WeeklyGoal) -> None:
    db.execute(
        """INSERT INTO weekly_goals (week_start, target_minutes) VALUES (?, ?)
           ON CONFLICT(week_start) DO UPDATE SET target_minutes=excluded.target_minutes""",
        (goal.week_start.isoformat(), goal.target_minutes),
    )


def find_goal(db: Connection, monday: date) -> WeeklyGoal | None:
    row = db.execute(
        "SELECT target_minutes FROM weekly_goals WHERE week_start=?",
        (monday.isoformat(),),
    ).fetchone()
    return WeeklyGoal(monday, row[0]) if row else None


def goals(db: Connection) -> list[WeeklyGoal]:
    rows = db.execute(
        "SELECT week_start, target_minutes FROM weekly_goals ORDER BY week_start"
    )
    return [WeeklyGoal(date.fromisoformat(day), target) for day, target in rows]


def delete_goal(db: Connection, monday: date) -> bool:
    cursor = db.execute(
        "DELETE FROM weekly_goals WHERE week_start=?", (monday.isoformat(),)
    )
    return cursor.rowcount == 1
