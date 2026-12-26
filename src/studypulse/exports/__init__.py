"""UTF-8 CSV snapshots with stable headers even for empty collections."""

import csv
from dataclasses import fields
from io import StringIO

from studypulse.models import Assignment, Course, Exam, StudySession, WeeklyGoal


def csv_bytes[T: (Course, Assignment, Exam, StudySession, WeeklyGoal)](
    model: type[T],
    records: list[T],
) -> bytes:
    output = StringIO(newline="")
    writer = csv.writer(output)
    columns = [field.name for field in fields(model)]
    writer.writerow(columns)
    for record in records:
        writer.writerow(getattr(record, name) for name in columns)
    return output.getvalue().encode("utf-8")
