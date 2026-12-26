"""Static schema statements executed inside the caller's transaction."""

# '+0 days' normalizes impossible dates. IS rejects NULL from failed parsing.
SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL CHECK (trim(name, char(9,10,11,12,13,32)) <> '')
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS assignments (
        id INTEGER PRIMARY KEY,
        course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
        title TEXT NOT NULL CHECK (trim(title, char(9,10,11,12,13,32)) <> ''),
        due_date TEXT NOT NULL CHECK (
            due_date >= '0001-01-01' AND due_date IS date(due_date, '+0 days')
        ),
        priority TEXT NOT NULL CHECK (priority IN ('low', 'medium', 'high')),
        status TEXT NOT NULL CHECK (status IN ('pending', 'in progress', 'completed'))
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS exams (
        id INTEGER PRIMARY KEY,
        course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
        name TEXT NOT NULL CHECK (trim(name, char(9,10,11,12,13,32)) <> ''),
        exam_date TEXT NOT NULL CHECK (
            exam_date >= '0001-01-01' AND exam_date IS date(exam_date, '+0 days')
        ),
        preparation_status TEXT NOT NULL CHECK (
            preparation_status IN ('not started', 'preparing', 'ready')
        )
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS study_sessions (
        id INTEGER PRIMARY KEY,
        course_id INTEGER NOT NULL REFERENCES courses(id) ON DELETE RESTRICT,
        study_date TEXT NOT NULL CHECK (
            study_date >= '0001-01-01' AND study_date IS date(study_date, '+0 days')
        ),
        duration_minutes INTEGER NOT NULL CHECK (duration_minutes > 0)
    ) STRICT
    """,
    """
    CREATE TABLE IF NOT EXISTS weekly_goals (
        week_start TEXT PRIMARY KEY NOT NULL CHECK (
            week_start >= '0001-01-01' AND week_start IS date(week_start, '+0 days')
            AND strftime('%w', week_start) = '1'
        ),
        target_minutes INTEGER NOT NULL CHECK (target_minutes > 0)
    ) STRICT
    """,
    # The local date changes over time, so check it at write time.
    """
    CREATE TRIGGER IF NOT EXISTS prevent_future_session_insert
    BEFORE INSERT ON study_sessions WHEN NEW.study_date > date('now', 'localtime')
    BEGIN
        SELECT RAISE(ABORT, 'Study date cannot be in the future');
    END
    """,
    """
    CREATE TRIGGER IF NOT EXISTS prevent_future_session_update
    BEFORE UPDATE OF study_date ON study_sessions
    WHEN NEW.study_date > date('now', 'localtime')
    BEGIN
        SELECT RAISE(ABORT, 'Study date cannot be in the future');
    END
    """,
)
