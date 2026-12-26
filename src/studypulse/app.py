"""StudyPulse local web application."""

import streamlit as st

from studypulse.ui.downloads import export_page
from studypulse.ui.records import assignment_page, course_page, exam_page, session_page
from studypulse.ui.reports import analytics_page, dashboard, goal_page

PAGES = {
    "Dashboard": dashboard,
    "Courses": course_page,
    "Assignments": assignment_page,
    "Exams": exam_page,
    "Study Sessions": session_page,
    "Weekly Goals": goal_page,
    "Analytics": analytics_page,
    "Data Export": export_page,
}


def main() -> None:
    st.set_page_config(page_title="StudyPulse", layout="wide")
    st.sidebar.title("StudyPulse")
    page = st.sidebar.radio("Workspace", list(PAGES), key="page")
    st.sidebar.divider()
    st.sidebar.caption("Local workspace · SQLite")
    st.title(page)
    if notice := st.session_state.pop("notice", None):
        st.success(notice)
    PAGES[page]()


if __name__ == "__main__":
    main()
