# StudyPulse requirements

## Background and scope

University students balancing several courses need to decide what to work on
next and whether they are meeting their study goals. StudyPulse will bring
deadlines, exam preparation and time records into one local web app for one
student. The initial scope assumes a single device and no online account.

These Stage 2 requirements describe planned behavior. The date conventions,
status choices and calculations below are proposals for review.

## Functional requirements and acceptance criteria

Use local calendar dates. A week runs from Monday through Sunday, inclusive.
Each assignment, exam and study session belongs to one course. The course
serves as the subject for reporting.

| Feature | Required behavior | Acceptance example |
| --- | --- | --- |
| Courses | Create and rename courses. Confirm deletion and block it while linked records exist. | Renaming Algebra updates its label on existing assignments. Deleting an empty course removes it after confirmation. A linked course remains intact with an explanation. |
| Assignments | Create and edit a title, course, due date, priority (low, medium, high) and status (pending, in progress, completed). Combine course, priority, status and overdue filters. | With high priority and overdue selected, only unfinished high-priority work due before today appears. Work due today and completed work are excluded. Clearing filters restores the list. |
| Exams | Record a course, exam name and date. Track preparation as not started, preparing or ready. Show calendar days remaining. | An exam tomorrow shows one day remaining, today's shows “Today” and yesterday's shows “Past”. Changing preparation to ready preserves the date. |
| Study sessions | Record subject, study date and duration in positive whole minutes. | Two sessions of 25 and 35 minutes for one subject on the same day remain separate and contribute 60 minutes in total. |
| Weekly goals | Set or edit a positive target in minutes for a specific week. Divide that week's logged minutes by the target and multiply by 100. | With a 120-minute goal, 90 minutes shows 75% and 150 shows 125%. The following Monday starts a new total. An unset goal shows “No goal set”. |
| Dashboard | Show overdue work, upcoming unfinished assignments and exams in date order, current weekly minutes, goal progress and overall assignment completion. | Two completed assignments out of five show 40%. With no assignments, show “No assignments”. The nearest upcoming deadline appears first. |
| Analytics | Chart daily study minutes for the selected week and each subject's share of that week's total. | With 30 minutes of Algebra and 90 of History, shares are 25% and 75%. Days without sessions show zero. An empty week shows no distribution. |
| CSV export | Let the student download courses, assignments, exams, sessions or goals as separate UTF-8 CSV files with headers, ISO dates and explicit duration units where applicable. | An exported session matches its saved date and minutes. A subject containing a comma reads back as one field. An empty dataset exports headers only. |
| Persistence | Save records and relationships locally in SQLite. | After closing and reopening the app, saved records, edits and links remain available and deleted records stay deleted. |

## Non-functional requirements

- **Privacy and availability.** Core features must work offline after setup.
  Keep records on the student's device and export only on request.
- **Usability.** Label dates and units consistently. Provide text summaries
  alongside charts and make overdue status understandable without color.
- **Reliability.** Keep related writes atomic and enforce valid course references.
  A failed save must leave the previous state intact.
- **Maintainability.** Keep calculations independent of the interface and
  allow a fixed reference date for reproducible boundary tests.

## Validation and error handling

Trim names and titles and reject blank values. Require existing courses,
valid calendar dates and supported priority and status values. Allow past
deadlines and exams. Reject future study dates, fractional or nonpositive
session minutes and invalid weekly targets.

For invalid input, identify the field, explain how to correct it and preserve
the form for editing. Save no changes. If SQLite is locked or unavailable,
explain that the operation failed and offer a retry. If export fails, keep
the stored records unchanged and allow another download attempt. Avoid
displaying raw tracebacks or sensitive configuration.

## Proposed project structure

The following paths describe future responsibilities.

| Path | Responsibility |
| --- | --- |
| `src/studypulse/app.py` | Start Streamlit and connect the interface to services. |
| `src/studypulse/ui/` | Render pages, forms, feedback and Plotly charts. |
| `src/studypulse/database/` | Manage SQLite connections, schema, transactions and queries. |
| `src/studypulse/services/` | Validate input, coordinate writes and calculate overdue status, countdowns, goals and completion rates. |
| `src/studypulse/analytics/` | Aggregate study records with Pandas for weekly and subject views. |
| `src/studypulse/exports/` | Format records as CSV for download. |
| `tests/` | Cover rules, aggregates, exports and isolated storage behavior. |

The interface calls services for records and calculations. Services coordinate
database access and pass records to analytics or export functions. Pages
contain no SQL, and data processing requires no running Streamlit session.

## Optional future features

A Pomodoro timer, GPA calculator, theme switching and bilingual support are
outside the initial acceptance criteria.
