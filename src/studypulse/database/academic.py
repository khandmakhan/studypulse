"""Academic queries. The caller owns the transaction."""

from datetime import date
from sqlite3 import Connection

from studypulse.models import (
    Assignment,
    AssignmentPriority,
    AssignmentStatus,
    Course,
    Exam,
    ExamPreparationStatus,
)

from . import insert


def add(db: Connection, record: Course | Assignment | Exam) -> int:
    insert(db, record)
    return db.execute("SELECT last_insert_rowid()").fetchone()[0]


def find_course(db: Connection, course_id: int) -> Course | None:
    row = db.execute("SELECT name, id FROM courses WHERE id=?", (course_id,)).fetchone()
    return Course(*row) if row else None


def courses(db: Connection) -> list[Course]:
    return [
        Course(*row)
        for row in db.execute("SELECT name, id FROM courses ORDER BY name, id")
    ]


def rename_course(db: Connection, course_id: int, name: str) -> None:
    db.execute("UPDATE courses SET name=? WHERE id=?", (name, course_id))


def course_has_links(db: Connection, course_id: int) -> bool:
    return bool(
        db.execute(
            """SELECT EXISTS(SELECT 1 FROM assignments WHERE course_id=?1)
               OR EXISTS(SELECT 1 FROM exams WHERE course_id=?1)
               OR EXISTS(SELECT 1 FROM study_sessions WHERE course_id=?1)""",
            (course_id,),
        ).fetchone()[0]
    )


def delete_course(db: Connection, course_id: int) -> None:
    db.execute("DELETE FROM courses WHERE id=?", (course_id,))


_ASSIGNMENTS = (
    "SELECT course_id, title, due_date, priority, status, id FROM assignments"
)
_EXAMS = "SELECT course_id, name, exam_date, preparation_status, id FROM exams"


def _assignment(row: tuple) -> Assignment:
    course, title, due, priority, status, key = row
    return Assignment(
        course,
        title,
        date.fromisoformat(due),
        AssignmentPriority(priority),
        AssignmentStatus(status),
        key,
    )


def find_assignment(db: Connection, assignment_id: int) -> Assignment | None:
    row = db.execute(_ASSIGNMENTS + " WHERE id=?", (assignment_id,)).fetchone()
    return _assignment(row) if row else None


def assignments(
    db: Connection,
    course_id: int | None,
    priority: AssignmentPriority | None,
    status: AssignmentStatus | None,
) -> list[Assignment]:
    rows = db.execute(
        _ASSIGNMENTS
        + """
        WHERE (?1 IS NULL OR course_id=?1)
          AND (?2 IS NULL OR priority=?2)
          AND (?3 IS NULL OR status=?3)
        ORDER BY due_date, id""",
        (course_id, priority, status),
    )
    return [_assignment(row) for row in rows]


def update_assignment(db: Connection, item: Assignment) -> None:
    db.execute(
        """UPDATE assignments SET course_id=?, title=?, due_date=?, priority=?, status=?
           WHERE id=?""",
        (
            item.course_id,
            item.title,
            item.due_date.isoformat(),
            item.priority,
            item.status,
            item.id,
        ),
    )


def delete_assignment(db: Connection, assignment_id: int) -> None:
    db.execute("DELETE FROM assignments WHERE id=?", (assignment_id,))


def _exam(row: tuple) -> Exam:
    course, name, day, status, key = row
    return Exam(
        course, name, date.fromisoformat(day), ExamPreparationStatus(status), key
    )


def find_exam(db: Connection, exam_id: int) -> Exam | None:
    row = db.execute(_EXAMS + " WHERE id=?", (exam_id,)).fetchone()
    return _exam(row) if row else None


def exams(db: Connection) -> list[Exam]:
    return [_exam(row) for row in db.execute(_EXAMS + " ORDER BY exam_date, id")]


def update_exam(db: Connection, item: Exam) -> None:
    db.execute(
        """UPDATE exams SET course_id=?, name=?, exam_date=?, preparation_status=?
           WHERE id=?""",
        (
            item.course_id,
            item.name,
            item.exam_date.isoformat(),
            item.preparation_status,
            item.id,
        ),
    )


def delete_exam(db: Connection, exam_id: int) -> None:
    db.execute("DELETE FROM exams WHERE id=?", (exam_id,))
