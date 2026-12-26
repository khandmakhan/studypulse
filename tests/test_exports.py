import csv
from datetime import date
from io import StringIO

import pytest

from studypulse.exports import csv_bytes
from studypulse.services import assignments, courses, exams, goals, study
from studypulse.ui.downloads import snapshot

NAME = '数学, "A"'
EXPECTED = {
    "courses": (["name", "id"], [NAME, "1"]),
    "assignments": (
        ["course_id", "title", "due_date", "priority", "status", "id"],
        ["1", "Résumé", "2024-02-29", "high", "in progress", "1"],
    ),
    "exams": (
        ["course_id", "name", "exam_date", "preparation_status", "id"],
        ["1", "Final", "2024-02-29", "not started", "1"],
    ),
    "study_sessions": (
        ["course_id", "study_date", "duration_minutes", "id"],
        ["1", "2024-02-29", "35", "1"],
    ),
    "weekly_goals": (["week_start", "target_minutes"], ["2024-02-26", "120"]),
}


@pytest.mark.parametrize("populated", [False, True])
def test_csv_snapshot(db, populated):
    if populated:
        day = date(2024, 2, 29)
        key = courses.create_course(db, NAME).id
        assignments.create_assignment(db, key, "Résumé", day, "high", "in progress")
        exams.create_exam(db, key, "Final", day)
        study.create_session(db, key, day, 35)
        goals.set_goal(db, day, 120)

    before = snapshot(db)
    assert sorted(name for name, _, _ in before) == sorted(EXPECTED)
    for name, model, rows in before:
        contents = csv_bytes(model, rows).decode("utf-8")
        header, record = EXPECTED[name]
        assert list(csv.reader(StringIO(contents))) == (
            [header, record] if populated else [header]
        )
    assert snapshot(db) == before
