"""Typed StudyPulse records. SQLite assigns missing IDs on insertion."""

from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class AssignmentPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class AssignmentStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in progress"
    COMPLETED = "completed"


class ExamPreparationStatus(StrEnum):
    NOT_STARTED = "not started"
    PREPARING = "preparing"
    READY = "ready"


@dataclass(frozen=True)
class Course:
    name: str
    id: int | None = None


@dataclass(frozen=True)
class Assignment:
    course_id: int
    title: str
    due_date: date
    priority: AssignmentPriority
    status: AssignmentStatus
    id: int | None = None


@dataclass(frozen=True)
class Exam:
    course_id: int
    name: str
    exam_date: date
    preparation_status: ExamPreparationStatus
    id: int | None = None


@dataclass(frozen=True)
class StudySession:
    course_id: int
    study_date: date
    duration_minutes: int
    id: int | None = None


@dataclass(frozen=True)
class WeeklyGoal:
    week_start: date
    target_minutes: int
