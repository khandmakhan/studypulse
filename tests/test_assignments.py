from datetime import date

import pytest

from studypulse.models import Assignment, AssignmentPriority, AssignmentStatus
from studypulse.services import RecordNotFoundError
from studypulse.services import assignments as tasks

PAST = date(2024, 2, 28)
TODAY = date(2024, 2, 29)
NEXT = date(2024, 3, 1)


def test_assignment_lifecycle(db, course, other):
    item = tasks.create_assignment(db, course, " Essay ", TODAY, "medium")
    assert tasks.get_assignment(db, item.id) == Assignment(
        course,
        "Essay",
        TODAY,
        AssignmentPriority.MEDIUM,
        AssignmentStatus.PENDING,
        item.id,
    )
    tasks.edit_assignment(db, item.id, other, " Quiz ", NEXT, "low", "in progress")
    assert tasks.get_assignment(db, item.id) == Assignment(
        other,
        "Quiz",
        NEXT,
        AssignmentPriority.LOW,
        AssignmentStatus.IN_PROGRESS,
        item.id,
    )
    tasks.change_assignment_status(db, item.id, "completed")
    assert tasks.get_assignment(db, item.id).status is AssignmentStatus.COMPLETED
    tasks.delete_assignment(db, item.id)
    with pytest.raises(RecordNotFoundError):
        tasks.get_assignment(db, item.id)


def test_filters_and_deadline_boundaries(db, course, other):
    future = tasks.create_assignment(db, other, "Later", NEXT, "high")
    late = tasks.create_assignment(db, course, "Late", PAST, "high")
    done = tasks.create_assignment(db, course, "Done", PAST, "high", "completed")
    now = tasks.create_assignment(db, course, "Now", TODAY, "low")
    started = tasks.create_assignment(db, other, "Draft", PAST, "low", "in progress")

    def select(**filters):
        return tasks.list_assignments(db, reference_date=TODAY, **filters)

    assert select() == [late, done, started, now, future]
    assert select(course_id=course) == [late, done, now]
    assert select(priority="high") == [late, done, future]
    assert select(status="pending") == [late, now, future]
    assert select(overdue=True) == [late, started]
    assert select(overdue=False) == [done, now, future]
    assert select(
        course_id=course, priority="high", status="pending", overdue=True
    ) == [late]
    with pytest.raises(ValueError, match="Overdue"):
        select(overdue=1)


@pytest.mark.parametrize(
    "changes",
    [
        {"priority": "urgent"},
        {"status": "done"},
        {"status": 0},
        {"title": " "},
        {"due_date": "2024-02-30"},
        {"course_id": None},
    ],
)
def test_invalid_assignment(db, course, changes):
    fields = dict(course_id=course, title="Essay", due_date=TODAY, priority="low")
    with pytest.raises(ValueError):
        tasks.create_assignment(db, **(fields | changes))
    assert tasks.list_assignments(db) == []


def test_missing_course(db):
    with pytest.raises(RecordNotFoundError):
        tasks.create_assignment(db, 999, "Essay", TODAY, "low")
