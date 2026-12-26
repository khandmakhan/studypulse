from datetime import date
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from studypulse import app
from studypulse.database import database
from studypulse.services import assignments, courses, exams, study
from studypulse.ui import records, reports

TODAY = date(2024, 2, 29)


@pytest.fixture
def workspace(db_path, monkeypatch):
    monkeypatch.setenv("STUDYPULSE_DB", str(db_path))
    clock = Mock(wraps=date)
    clock.today.return_value = TODAY
    for module in (records, reports):
        monkeypatch.setattr(module, "date", clock)
    # The services resolve omitted reference dates independently of the UI.
    for module in (assignments, exams):
        monkeypatch.setattr(
            module, "reference_day", lambda day: TODAY if day is None else day
        )
    return AppTest.from_file(app.__file__, default_timeout=20).run()


def open_page(at: AppTest, page: str) -> None:
    at.sidebar.radio(key="page").set_value(page).run()
    assert not at.exception and not at.error
    assert at.main.title[0].value == page


def metrics(at: AppTest) -> dict[str, str]:
    return {item.label: item.value for item in at.metric}


def submit(at: AppTest, label: str) -> None:
    next(button for button in at.button if button.label == label).click().run()
    assert not at.exception and not at.error
    assert at.success


def test_empty_pages(workspace):
    at = workspace
    assert not at.exception and not at.error
    assert metrics(at)["Assignments completed"] == "No assignments"
    assert metrics(at)["Weekly goal"] == "No goal set"
    for page, hint in [
        ("Courses", "first course"),
        ("Assignments", "create a course"),
        ("Exams", "create a course"),
        ("Study Sessions", "create a course"),
        ("Weekly Goals", "first target"),
        ("Analytics", "No study time"),
    ]:
        open_page(at, page)
        assert any(hint in message.value for message in at.info)
    open_page(at, "Data Export")
    assert sum(c.value == "0 records" for c in at.caption) == 5


def test_correct_blank_course_create_assignment_and_confirm_delete(workspace):
    at = workspace
    open_page(at, "Courses")
    at.button[0].click().run()
    assert not at.exception
    assert "nonblank course name" in at.error[0].value
    at.text_input[0].set_value("Algebra")
    submit(at, "Create course")
    assert at.dataframe[0].value["Course"].tolist() == ["Algebra"]
    open_page(at, "Assignments")
    at.text_input[0].set_value("Proof")
    submit(at, "Save assignment")
    assert at.dataframe[0].value["Deadline"].tolist() == ["Due today"]
    open_page(at, "Courses")
    at.selectbox[0].set_value(1).run()
    at.text_input[0].set_value("Logic")
    submit(at, "Rename course")
    at.selectbox[0].set_value(1).run()
    assert at.button[-1].disabled
    at.checkbox[0].check().run()
    at.button[-1].click().run()
    assert not at.exception
    assert "Reassign" in at.error[0].value
    open_page(at, "Assignments")
    assert at.dataframe[0].value["Course"].tolist() == ["Logic"]
    picker = next(box for box in at.selectbox if box.label == "Create or edit")
    picker.set_value(1).run()
    at.text_input[0].set_value("Revised proof")
    submit(at, "Save assignment")
    assert at.dataframe[0].value["Assignment"].tolist() == ["Revised proof"]


def test_exam_creation_and_edit(workspace, db_path):
    at = workspace
    with database(db_path) as db:
        courses.create_course(db, "History")
    open_page(at, "Exams")
    at.text_input[0].set_value("Quiz")
    submit(at, "Save exam")
    assert at.dataframe[0].value["Countdown"].tolist() == ["Today"]
    at.selectbox[0].set_value(1).run()
    at.text_input[0].set_value("Final")
    at.date_input[0].set_value(date(2024, 3, 1))
    submit(at, "Save exam")
    assert at.dataframe[0].value["Exam"].tolist() == ["Final"]
    assert at.dataframe[0].value["Countdown"].tolist() == ["In 1 day"]


def test_record_time_goal_and_dashboard(workspace, db_path):
    at = workspace
    with database(db_path) as db:
        key = courses.create_course(db, "History").id
        past = date(2024, 2, 25)
        study.create_session(db, key, past, 60)
        assignments.create_assignment(db, key, "Late", past, "low")
        assignments.create_assignment(db, key, "Done", TODAY, "high", "completed")
        exams.create_exam(db, key, "Old", past)
        exams.create_exam(db, key, "Final", TODAY)
    open_page(at, "Study Sessions")
    at.number_input[0].set_value(75)
    submit(at, "Save session")
    picker = next(box for box in at.selectbox if box.label == "Create or edit")
    picker.set_value(2).run()
    assert at.number_input[0].value == 75
    at.number_input[0].set_value(90)
    submit(at, "Save session")
    open_page(at, "Weekly Goals")
    at.date_input[0].set_value(TODAY).run()
    at.number_input[0].set_value(120)
    submit(at, "Save goal")
    assert metrics(at)["Completion"] == "75.0%"
    assert metrics(at)["Remaining (min)"] == "30"
    open_page(at, "Dashboard")
    assert metrics(at) == {
        "Active courses": "1",
        "Pending assignments": "1",
        "Overdue assignments": "1",
        "Exams today or later": "1",
        "Study this week (min)": "90",
        "Weekly goal": "75.0%",
        "Assignments completed": "50.0%",
    }
    assert at.dataframe[0].value["Exam"].tolist() == ["Final"]
    open_page(at, "Analytics")
    at.date_input[0].set_value(TODAY).run()
    assert not at.exception
    assert at.dataframe[0].value["Minutes"].tolist() == [90]


def test_unavailable_database(db_path, monkeypatch):
    monkeypatch.setenv("STUDYPULSE_DB", str(db_path / "missing.sqlite3"))
    at = AppTest.from_file(app.__file__, default_timeout=20).run()
    assert not at.exception
    assert "retry" in at.error[0].value
    assert str(db_path) not in at.error[0].value
