"""Weekly planning, dashboard and study analytics."""

from datetime import date

import plotly.express as px
import streamlit as st

from studypulse.analytics import by_course, completion, daily_minutes
from studypulse.models import AssignmentStatus
from studypulse.services import assignments, exams, goals, study

from .common import call, cards, confirm, percent, save, table
from .records import course_names


def selected_week(key: str) -> date:
    selected = st.date_input("Choose any date in the week", key=key, width=260)
    monday, sunday = goals.week_bounds(selected)
    st.caption(f"Monday {monday} through Sunday {sunday}")
    return monday


def goal_page() -> None:
    monday = selected_week("goal_week")
    p = call(goals.weekly_progress, monday)
    cards(
        {
            "Recorded (min)": p.total_minutes,
            "Target (min)": p.target_minutes or "—",
            "Completion": percent(p.completion_percentage),
            "Remaining (min)": p.remaining_minutes if p.target_minutes else "—",
        }
    )
    if p.target_minutes:
        st.progress(min(1.0, p.completion_percentage / 100))
    key = f"goal_{monday}_{st.session_state.get('revision', 0)}"
    with st.form(key):
        target = st.number_input(
            "Weekly target (minutes)",
            1,
            value=p.target_minutes,
            step=1,
            key=key + "_minutes",
        )
        if st.form_submit_button("Save goal", type="primary"):
            save("Weekly goal saved.", goals.set_goal, monday, target)
    if p.target_minutes:
        confirm(key, f"goal for {monday}", goals.delete_goal, monday)
    st.subheader("Saved goals")
    table(
        [
            {"Week starting": g.week_start, "Target (minutes)": g.target_minutes}
            for g in reversed(call(goals.list_goals))
        ],
        "Choose a week and save your first target.",
    )


def activity(day: date):
    monday, sunday = goals.week_bounds(day)
    sessions = call(study.list_sessions, start_date=monday, end_date=sunday)
    data = daily_minutes(sessions, day)
    data["Day"] = [d.strftime("%a %d") for d in data["Date"]]
    st.subheader("Weekly study activity")
    st.caption(
        f"{monday} – {sunday} · {int(data['Minutes'].sum())} minutes across "
        f"{int(data['Minutes'].gt(0).sum())} active days"
    )
    fig = px.bar(data, x="Day", y="Minutes", color_discrete_sequence=["#375ED4"])
    fig.update_layout(height=300, margin=dict(t=15, b=20), xaxis_type="category")
    st.plotly_chart(fig, key="daily_chart", theme=None)
    if not sessions:
        st.info("No study time logged this week. Record a session in Study Sessions.")
    return sessions


def dashboard() -> None:
    today = date.today()
    names = course_names()
    tasks = call(assignments.list_assignments)
    upcoming = [
        x for x in call(exams.list_exams) if exams.days_remaining(x, today) >= 0
    ]
    progress = call(goals.weekly_progress, today)
    done, total, rate = completion(tasks)
    st.caption(today.strftime("%A, %d %B %Y"))
    cards(
        {
            "Active courses": len(names),
            "Pending assignments": sum(
                x.status == AssignmentStatus.PENDING for x in tasks
            ),
            "Overdue assignments": sum(assignments.is_overdue(x, today) for x in tasks),
            "Exams today or later": len(upcoming),
        }
    )
    cards(
        {
            "Study this week (min)": progress.total_minutes,
            "Weekly goal": percent(progress.completion_percentage),
            "Assignments completed": percent(rate) if total else "No assignments",
        }
    )
    if not names:
        st.info("Start in Courses to add your first subject.")
    left, right = st.columns([5, 4], gap="large")
    with left:
        activity(today)
    with right:
        st.subheader("Upcoming deadlines")
        deadlines = [
            {"Date": x.due_date, "Assignment": x.title, "Course": names[x.course_id]}
            for x in tasks
            if x.status != AssignmentStatus.COMPLETED and x.due_date >= today
        ]
        table(deadlines, "No upcoming assignment deadlines.")
        st.subheader("Upcoming exams")
        table(
            [
                {"Date": x.exam_date, "Exam": x.name, "Course": names[x.course_id]}
                for x in upcoming
            ],
            "No upcoming exams.",
        )


def analytics_page() -> None:
    day = selected_week("analysis_week")
    done, total, rate = completion(call(assignments.list_assignments))
    st.write(
        f"All-time assignments · {done} of {total} complete ({percent(rate)})"
        if total
        else "No assignments recorded."
    )
    sessions = activity(day)
    if not sessions:
        return
    data = by_course(sessions, course_names())
    a, b = st.columns(2)
    a.subheader("Time by course")
    a.plotly_chart(
        px.bar(
            data,
            x="Minutes",
            y="Course",
            orientation="h",
            color_discrete_sequence=["#6950C6"],
        ),
        key="course_chart",
        theme=None,
    )
    b.subheader("Share of study minutes")
    b.plotly_chart(
        px.pie(
            data,
            names="Course",
            values="Minutes",
            hole=0.55,
            color_discrete_sequence=px.colors.qualitative.Safe,
        ),
        key="share_chart",
        theme=None,
    )
    st.dataframe(data[["Course", "Minutes", "Share (%)"]].round(2), hide_index=True)
