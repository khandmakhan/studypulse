"""Exam management and calendar rules."""

from dataclasses import replace
from datetime import date
from enum import StrEnum
from sqlite3 import Connection

from studypulse.database import academic
from studypulse.models import Exam, ExamPreparationStatus

from . import RecordNotFoundError
from .courses import get_course
from .validation import calendar_date, choice, identifier, reference_day, text


def _validated(
    db: Connection,
    course_id: int,
    name: str,
    exam_date: date,
    preparation_status: ExamPreparationStatus | str,
) -> Exam:
    get_course(db, course_id)
    return Exam(
        course_id,
        text(name, "exam name"),
        calendar_date(exam_date, "Exam date"),
        choice(ExamPreparationStatus, preparation_status),
    )


def create_exam(
    db: Connection,
    course_id: int,
    name: str,
    exam_date: date,
    preparation_status: ExamPreparationStatus | str = ExamPreparationStatus.NOT_STARTED,
) -> Exam:
    item = _validated(db, course_id, name, exam_date, preparation_status)
    return replace(item, id=academic.add(db, item))


def get_exam(db: Connection, exam_id: int) -> Exam:
    key = identifier(exam_id, "Exam ID")
    item = academic.find_exam(db, key)
    if item is None:
        raise RecordNotFoundError(f"Exam {key} does not exist.")
    return item


def edit_exam(
    db: Connection,
    exam_id: int,
    course_id: int,
    name: str,
    exam_date: date,
    preparation_status: ExamPreparationStatus | str,
) -> Exam:
    """Replace all editable fields while retaining the record ID."""
    get_exam(db, exam_id)
    item = _validated(db, course_id, name, exam_date, preparation_status)
    updated = replace(item, id=exam_id)
    academic.update_exam(db, updated)
    return updated


def update_preparation_status(
    db: Connection,
    exam_id: int,
    preparation_status: ExamPreparationStatus | str,
) -> Exam:
    item = get_exam(db, exam_id)
    updated = replace(
        item, preparation_status=choice(ExamPreparationStatus, preparation_status)
    )
    academic.update_exam(db, updated)
    return updated


def delete_exam(db: Connection, exam_id: int) -> None:
    get_exam(db, exam_id)
    academic.delete_exam(db, exam_id)


def list_exams(db: Connection) -> list[Exam]:
    return academic.exams(db)


class ExamTiming(StrEnum):
    PAST = "past"
    TODAY = "today"
    UPCOMING = "upcoming"


def days_remaining(exam: Exam, reference_date: date | None = None) -> int:
    """Return signed calendar days, with negative values for past exams."""
    day = calendar_date(exam.exam_date, "Exam date")
    return (day - reference_day(reference_date)).days


def exam_timing(exam: Exam, reference_date: date | None = None) -> ExamTiming:
    days = days_remaining(exam, reference_date)
    if days < 0:
        return ExamTiming.PAST
    return ExamTiming.TODAY if days == 0 else ExamTiming.UPCOMING
