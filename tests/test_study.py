from datetime import date

import pytest

from studypulse.models import StudySession
from studypulse.services import RecordNotFoundError, study

START = date(2024, 1, 1)
END = date(2024, 1, 2)


def test_session_lifecycle_and_failed_edit(db, course, other):
    item = study.create_session(db, course, START, 25)
    with pytest.raises(ValueError, match="future"):
        study.edit_session(db, item.id, course, date.max, 45)
    assert study.get_session(db, item.id) == StudySession(course, START, 25, item.id)
    study.edit_session(db, item.id, other, END, 35)
    assert study.get_session(db, item.id) == StudySession(other, END, 35, item.id)
    study.delete_session(db, item.id)
    with pytest.raises(RecordNotFoundError):
        study.get_session(db, item.id)


def test_inclusive_filters_and_same_day_sessions(db, course, other):
    last = study.create_session(db, other, END, 10)
    first = study.create_session(db, course, START, 25)
    second = study.create_session(db, course, START, 35)
    extra = study.create_session(db, other, START, 20)
    assert study.list_sessions(db) == [first, second, extra, last]
    assert study.list_sessions(db, course_id=other) == [extra, last]
    assert study.list_sessions(db, start_date=END) == [last]
    assert study.list_sessions(db, end_date=START) == [first, second, extra]
    assert study.list_sessions(
        db, course_id=course, start_date=START, end_date=START
    ) == [first, second]
    with pytest.raises(ValueError, match="Start date"):
        study.list_sessions(db, start_date=END, end_date=START)
    with pytest.raises(RecordNotFoundError):
        study.list_sessions(db, course_id=999)


@pytest.mark.parametrize("minutes", [0, -1, 1.5, True, False, 2**63])
def test_invalid_duration(db, course, minutes):
    with pytest.raises(ValueError, match="Duration"):
        study.create_session(db, course, START, minutes)
    assert study.list_sessions(db) == []
