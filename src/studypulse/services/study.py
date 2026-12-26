"""Study session management using local calendar dates."""

from dataclasses import replace
from datetime import date
from sqlite3 import Connection

from studypulse.database import study
from studypulse.models import StudySession

from . import RecordNotFoundError
from .courses import get_course
from .validation import calendar_date, identifier, positive_integer


def _validated(
    db: Connection,
    course_id: int,
    study_date: date,
    duration_minutes: int,
) -> StudySession:
    get_course(db, course_id)
    if calendar_date(study_date, "Study date") > date.today():
        raise ValueError("Study date cannot be in the future.")
    positive_integer(duration_minutes, "Duration in minutes")
    return StudySession(course_id, study_date, duration_minutes)


def create_session(
    db: Connection,
    course_id: int,
    study_date: date,
    duration_minutes: int,
) -> StudySession:
    session = _validated(db, course_id, study_date, duration_minutes)
    return replace(session, id=study.add_session(db, session))


def get_session(db: Connection, session_id: int) -> StudySession:
    session = study.find_session(db, identifier(session_id, "Session ID"))
    if session is None:
        raise RecordNotFoundError(f"Study session {session_id} does not exist.")
    return session


def list_sessions(
    db: Connection,
    *,
    course_id: int | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
) -> list[StudySession]:
    """Return sessions by date then ID. Either inclusive bound may be omitted."""
    if course_id is not None:
        get_course(db, course_id)
    if start_date is not None:
        calendar_date(start_date, "Start date")
    if end_date is not None:
        calendar_date(end_date, "End date")
    if start_date and end_date and start_date > end_date:
        raise ValueError("Start date must be on or before end date.")
    return study.sessions(db, course_id, start_date, end_date)


def edit_session(
    db: Connection,
    session_id: int,
    course_id: int,
    study_date: date,
    duration_minutes: int,
) -> StudySession:
    get_session(db, session_id)
    session = _validated(db, course_id, study_date, duration_minutes)
    updated = replace(session, id=session_id)
    study.update_session(db, updated)
    return updated


def delete_session(db: Connection, session_id: int) -> None:
    get_session(db, session_id)
    study.delete_session(db, session_id)
