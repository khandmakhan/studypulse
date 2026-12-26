"""Assignment management and calendar rules."""

from dataclasses import replace
from datetime import date
from sqlite3 import Connection

from studypulse.database import academic
from studypulse.models import Assignment, AssignmentPriority, AssignmentStatus

from . import RecordNotFoundError
from .courses import get_course
from .validation import calendar_date, choice, identifier, reference_day, text


def _validated(
    db: Connection,
    course_id: int,
    title: str,
    due_date: date,
    priority: AssignmentPriority | str,
    status: AssignmentStatus | str,
) -> Assignment:
    get_course(db, course_id)
    return Assignment(
        course_id,
        text(title, "assignment title"),
        calendar_date(due_date, "Due date"),
        choice(AssignmentPriority, priority),
        choice(AssignmentStatus, status),
    )


def create_assignment(
    db: Connection,
    course_id: int,
    title: str,
    due_date: date,
    priority: AssignmentPriority | str,
    status: AssignmentStatus | str = AssignmentStatus.PENDING,
) -> Assignment:
    item = _validated(db, course_id, title, due_date, priority, status)
    return replace(item, id=academic.add(db, item))


def get_assignment(db: Connection, assignment_id: int) -> Assignment:
    key = identifier(assignment_id, "Assignment ID")
    item = academic.find_assignment(db, key)
    if item is None:
        raise RecordNotFoundError(f"Assignment {key} does not exist.")
    return item


def edit_assignment(
    db: Connection,
    assignment_id: int,
    course_id: int,
    title: str,
    due_date: date,
    priority: AssignmentPriority | str,
    status: AssignmentStatus | str,
) -> Assignment:
    """Replace all editable fields while retaining the record ID."""
    get_assignment(db, assignment_id)
    item = _validated(db, course_id, title, due_date, priority, status)
    updated = replace(item, id=assignment_id)
    academic.update_assignment(db, updated)
    return updated


def change_assignment_status(
    db: Connection,
    assignment_id: int,
    status: AssignmentStatus | str,
) -> Assignment:
    item = get_assignment(db, assignment_id)
    updated = replace(item, status=choice(AssignmentStatus, status))
    academic.update_assignment(db, updated)
    return updated


def delete_assignment(db: Connection, assignment_id: int) -> None:
    get_assignment(db, assignment_id)
    academic.delete_assignment(db, assignment_id)


def is_overdue(assignment: Assignment, reference_date: date | None = None) -> bool:
    due = calendar_date(assignment.due_date, "Due date")
    status = choice(AssignmentStatus, assignment.status)
    return due < reference_day(reference_date) and status != AssignmentStatus.COMPLETED


def list_assignments(
    db: Connection,
    *,
    course_id: int | None = None,
    priority: AssignmentPriority | str | None = None,
    status: AssignmentStatus | str | None = None,
    overdue: bool | None = None,
    reference_date: date | None = None,
) -> list[Assignment]:
    """Combine filters in due-date order. None disables an individual filter."""
    if course_id is not None:
        get_course(db, course_id)
    if overdue is not None and type(overdue) is not bool:
        raise ValueError("Overdue must be True, False or None.")
    day = reference_day(reference_date)
    items = academic.assignments(
        db,
        course_id,
        choice(AssignmentPriority, priority) if priority is not None else None,
        choice(AssignmentStatus, status) if status is not None else None,
    )
    if overdue is None:
        return items
    return [item for item in items if is_overdue(item, day) == overdue]
