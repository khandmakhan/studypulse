"""Download a consistent snapshot of all five tables."""

import streamlit as st

from studypulse.exports import csv_bytes
from studypulse.models import Assignment, Course, Exam, StudySession, WeeklyGoal
from studypulse.services import assignments, courses, exams, goals, study

from .common import call


def snapshot(db):
    return [
        ("courses", Course, courses.list_courses(db)),
        ("assignments", Assignment, assignments.list_assignments(db)),
        ("exams", Exam, exams.list_exams(db)),
        ("study_sessions", StudySession, study.list_sessions(db)),
        ("weekly_goals", WeeklyGoal, goals.list_goals(db)),
    ]


def export_page() -> None:
    st.write(
        "Download all saved records as UTF-8 CSV. Empty files include column headers."
    )
    st.caption("Dates use YYYY-MM-DD. Match course_id to id in courses.csv.")
    for name, model, rows in call(snapshot):
        with st.container(border=True):
            left, right = st.columns([3, 1])
            left.subheader(name.replace("_", " ").title())
            left.caption(f"{len(rows)} records")
            right.download_button(
                "Download CSV",
                csv_bytes(model, rows),
                f"{name}.csv",
                "text/csv",
                key="csv_" + name,
                on_click="ignore",
            )
