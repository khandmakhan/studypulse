from datetime import date

import pytest

from studypulse.models import Course
from studypulse.services import CourseInUseError, RecordNotFoundError, courses
from studypulse.services.assignments import create_assignment
from studypulse.services.exams import create_exam
from studypulse.services.study import create_session


def test_course_lifecycle(db, other):
    item = courses.create_course(db, "  Algebra\t")
    assert courses.list_courses(db) == [
        Course("Algebra", item.id),
        Course("History", other),
    ]
    courses.rename_course(db, item.id, " Logic ")
    assert courses.get_course(db, item.id) == Course("Logic", item.id)
    courses.delete_course(db, item.id)
    with pytest.raises(RecordNotFoundError):
        courses.get_course(db, item.id)


@pytest.mark.parametrize("key", [0, -1, True, 1.5, "1", None, 2**63])
def test_invalid_id(db, course, key):
    with pytest.raises(ValueError, match="Course ID"):
        courses.delete_course(db, key)
    assert courses.get_course(db, course).name == "Algebra"


def test_blank_name_preserves_existing_courses(db, course):
    with pytest.raises(ValueError, match="course name"):
        courses.create_course(db, "")
    with pytest.raises(ValueError, match="course name"):
        courses.rename_course(db, course, " \t")
    assert courses.list_courses(db) == [Course("Algebra", course)]


day = date(2024, 1, 1)


@pytest.mark.parametrize(
    ("create", "args"),
    [
        (create_assignment, ("Essay", day, "low")),
        (create_exam, ("Final", day)),
        (create_session, (day, 25)),
    ],
)
def test_link_blocks_deletion(db, course, create, args):
    create(db, course, *args)
    with pytest.raises(CourseInUseError, match="Reassign"):
        courses.delete_course(db, course)
    assert courses.get_course(db, course).name == "Algebra"
