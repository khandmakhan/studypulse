from datetime import date

import pytest

from studypulse.models import Exam, ExamPreparationStatus
from studypulse.services import RecordNotFoundError, exams

DAY = date(2024, 2, 29)


def test_exam_lifecycle(db, course, other):
    item = exams.create_exam(db, course, " Quiz ", DAY)
    assert exams.get_exam(db, item.id) == Exam(
        course, "Quiz", DAY, ExamPreparationStatus.NOT_STARTED, item.id
    )
    later = date(2024, 3, 1)
    exams.edit_exam(db, item.id, other, "Final", later, "preparing")
    assert (
        exams.get_exam(db, item.id).preparation_status
        is ExamPreparationStatus.PREPARING
    )
    exams.update_preparation_status(db, item.id, "ready")
    assert exams.list_exams(db) == [
        Exam(other, "Final", later, ExamPreparationStatus.READY, item.id)
    ]
    exams.delete_exam(db, item.id)
    with pytest.raises(RecordNotFoundError):
        exams.get_exam(db, item.id)


def test_exam_calendar(db, course):
    future = exams.create_exam(db, course, "Next", date(2024, 3, 1))
    today = exams.create_exam(db, course, "Now", DAY)
    past = exams.create_exam(db, course, "Past", date(2024, 2, 28))
    items = exams.list_exams(db)
    assert items == [past, today, future]
    assert [exams.days_remaining(x, DAY) for x in items] == [-1, 0, 1]
    assert [exams.exam_timing(x, DAY) for x in items] == ["past", "today", "upcoming"]
    assert exams.days_remaining(future, date(2023, 12, 31)) == 61


@pytest.mark.parametrize(
    ("name", "day", "status"),
    [
        (" ", DAY, "ready"),
        ("Quiz", None, "ready"),
        ("Quiz", DAY, "finished"),
    ],
)
def test_invalid_exam(db, course, name, day, status):
    with pytest.raises(ValueError):
        exams.create_exam(db, course, name, day, status)
    assert exams.list_exams(db) == []
