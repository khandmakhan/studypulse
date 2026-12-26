"""Course, assignment, exam and study logs."""

from datetime import date

import streamlit as st

from studypulse.models import (
    AssignmentPriority,
    AssignmentStatus,
    ExamPreparationStatus,
)
from studypulse.services import assignments, courses, exams, study

from .common import call, confirm, save, table


def course_names() -> dict[int, str]:
    return {item.id: item.name for item in call(courses.list_courses)}


def choose(kind: str, records: list, labels: list[str]):
    options = {item.id: item for item in records}
    descriptions = {
        item.id: f"Edit #{item.id} · {label}" for item, label in zip(records, labels)
    }
    key = f"{kind}_{st.session_state.get('revision', 0)}"
    selected = st.selectbox(
        "Create or edit",
        [0, *options],
        key=key + "_pick",
        format_func=lambda i: descriptions.get(i, f"New {kind}"),
    )
    return options.get(selected), f"{key}_{selected}"


def course_page() -> None:
    items = call(courses.list_courses)
    table(
        [{"ID": c.id, "Course": c.name} for c in items],
        "Create your first course below.",
    )
    item, key = choose("course", items, [c.name for c in items])
    with st.form(key):
        name = st.text_input(
            "Course name", item.name if item else "", key=key + "_name"
        )
        if st.form_submit_button(
            "Rename course" if item else "Create course", type="primary"
        ):
            if item:
                save("Course renamed.", courses.rename_course, item.id, name)
            else:
                save("Course created.", courses.create_course, name)
    if item:
        confirm(key, item.name, courses.delete_course, item.id)


def course_picker(container, names: dict, key: str, item=None, optional=False):
    ids = ([0] if optional else []) + list(names)
    return container.selectbox(
        "Course",
        ids,
        index=ids.index(item.course_id) if item else 0,
        key=key + "_course",
        format_func=lambda i: f"{names[i]} · #{i}" if i else "All courses",
    )


def require_courses() -> dict:
    names = course_names()
    if not names:
        st.info("Open Courses and create a course before adding records here.")
        st.stop()
    return names


def assignment_page() -> None:
    names = require_courses()
    a, b, c, d = st.columns(4)
    course = course_picker(a, names, "af", optional=True)
    priority = b.selectbox("Priority", ["All", *AssignmentPriority], key="af_priority")
    status = c.selectbox("Status", ["All", *AssignmentStatus], key="af_status")
    overdue = d.selectbox("Deadline", ["All", "Overdue", "Not overdue"], key="af_due")
    items = call(
        assignments.list_assignments,
        course_id=course or None,
        priority=None if priority == "All" else priority,
        status=None if status == "All" else status,
        overdue=None if overdue == "All" else overdue == "Overdue",
    )
    table(
        [
            {
                "ID": x.id,
                "Assignment": x.title,
                "Course": names[x.course_id],
                "Due": x.due_date,
                "Priority": x.priority.value,
                "Status": x.status.value,
                "Deadline": "Overdue"
                if assignments.is_overdue(x)
                else "Due today"
                if x.due_date == date.today() and x.status != AssignmentStatus.COMPLETED
                else "",
            }
            for x in items
        ],
        "No matching assignments. Adjust filters or create one below.",
    )
    item, key = choose("assignment", items, [x.title for x in items])
    with st.form(key):
        title = st.text_input("Title", item.title if item else "", key=key + "_title")
        a, b = st.columns(2)
        course_id = course_picker(a, names, key, item)
        due = b.date_input(
            "Due date", item.due_date if item else date.today(), key=key + "_due"
        )
        priority = a.selectbox(
            "Priority",
            list(AssignmentPriority),
            key=key + "_priority",
            index=list(AssignmentPriority).index(item.priority) if item else 1,
        )
        status = b.selectbox(
            "Status",
            list(AssignmentStatus),
            key=key + "_status",
            index=list(AssignmentStatus).index(item.status) if item else 0,
        )
        if st.form_submit_button("Save assignment", type="primary"):
            args = course_id, title, due, priority, status
            if item:
                save("Assignment updated.", assignments.edit_assignment, item.id, *args)
            else:
                save("Assignment created.", assignments.create_assignment, *args)
    if item:
        confirm(key, item.title, assignments.delete_assignment, item.id)


def countdown(exam) -> str:
    days = exams.days_remaining(exam)
    return (
        "Past"
        if days < 0
        else "Today"
        if days == 0
        else f"In {days} day{'s' if days != 1 else ''}"
    )


def exam_page() -> None:
    names = require_courses()
    items = call(exams.list_exams)
    table(
        [
            {
                "ID": x.id,
                "Exam": x.name,
                "Course": names[x.course_id],
                "Date": x.exam_date,
                "Countdown": countdown(x),
                "Preparation": x.preparation_status.value,
            }
            for x in items
        ],
        "No exams scheduled. Add your first exam below.",
    )
    item, key = choose("exam", items, [x.name for x in items])
    with st.form(key):
        name = st.text_input("Exam name", item.name if item else "", key=key + "_name")
        a, b, c = st.columns(3)
        course_id = course_picker(a, names, key, item)
        day = b.date_input(
            "Exam date", item.exam_date if item else date.today(), key=key + "_day"
        )
        statuses = list(ExamPreparationStatus)
        status = c.selectbox(
            "Preparation",
            statuses,
            key=key + "_prep",
            index=statuses.index(item.preparation_status) if item else 0,
        )
        if st.form_submit_button("Save exam", type="primary"):
            if item:
                save(
                    "Exam updated.",
                    exams.edit_exam,
                    item.id,
                    course_id,
                    name,
                    day,
                    status,
                )
            else:
                save("Exam created.", exams.create_exam, course_id, name, day, status)
    if item:
        confirm(key, item.name, exams.delete_exam, item.id)


def session_page() -> None:
    names = require_courses()
    a, b, c = st.columns(3)
    course = course_picker(a, names, "sf", optional=True)
    start = b.date_input("From", None, key="sf_start")
    end = c.date_input("Through", None, key="sf_end")
    items = call(
        study.list_sessions, course_id=course or None, start_date=start, end_date=end
    )
    st.subheader(
        f"{sum(x.duration_minutes for x in items):,} minutes · {len(items)} sessions"
    )
    table(
        [
            {
                "ID": x.id,
                "Course": names[x.course_id],
                "Date": x.study_date,
                "Minutes": x.duration_minutes,
            }
            for x in items
        ],
        "No sessions match. Adjust the dates or log study time below.",
    )
    item, key = choose(
        "session", items, [f"{names[x.course_id]} · {x.study_date}" for x in items]
    )
    with st.form(key):
        a, b, c = st.columns(3)
        course_id = course_picker(a, names, key, item)
        day = b.date_input(
            "Study date",
            item.study_date if item else date.today(),
            max_value=date.today(),
            key=key + "_day",
        )
        minutes = c.number_input(
            "Duration (minutes)",
            1,
            value=item.duration_minutes if item else 30,
            step=1,
            key=key + "_minutes",
        )
        if st.form_submit_button("Save session", type="primary"):
            if item:
                save(
                    "Session updated.",
                    study.edit_session,
                    item.id,
                    course_id,
                    day,
                    minutes,
                )
            else:
                save("Session recorded.", study.create_session, course_id, day, minutes)
    if item:
        confirm(key, f"session #{item.id}", study.delete_session, item.id)
