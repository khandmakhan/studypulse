"""Course management and linked-record protection."""

from sqlite3 import Connection

from studypulse.database import academic
from studypulse.models import Course

from . import CourseInUseError, RecordNotFoundError
from .validation import identifier, text


def create_course(db: Connection, name: str) -> Course:
    course = Course(text(name, "course name"))
    return get_course(db, academic.add(db, course))


def get_course(db: Connection, course_id: int) -> Course:
    course = academic.find_course(db, identifier(course_id, "Course ID"))
    if course is None:
        raise RecordNotFoundError(
            f"Course {course_id} does not exist. Select an existing course."
        )
    return course


def list_courses(db: Connection) -> list[Course]:
    return academic.courses(db)


def rename_course(db: Connection, course_id: int, name: str) -> Course:
    get_course(db, course_id)
    name = text(name, "course name")
    academic.rename_course(db, course_id, name)
    return Course(name, course_id)


def delete_course(db: Connection, course_id: int) -> None:
    get_course(db, course_id)
    if academic.course_has_links(db, course_id):
        raise CourseInUseError(
            "Reassign or remove linked assignments, exams and study sessions first."
        )
    academic.delete_course(db, course_id)
