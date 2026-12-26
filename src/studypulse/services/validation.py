"""Shared input rules for academic records."""

from datetime import date
from enum import StrEnum


def identifier(value: int, field: str) -> int:
    return positive_integer(value, field)


def positive_integer(value: int, field: str) -> int:
    if type(value) is not int or not 0 < value < 2**63:
        raise ValueError(f"{field} must be a positive 64-bit integer.")
    return value


def text(value: str, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Enter a nonblank {field}.")
    return value.strip()


def calendar_date(value: date, field: str) -> date:
    if type(value) is not date:
        raise ValueError(f"{field} must be a calendar date (datetime.date).")
    return value


def reference_day(value: date | None) -> date:
    return date.today() if value is None else calendar_date(value, "Reference date")


def choice[T: StrEnum](kind: type[T], value: str) -> T:
    if type(value) is not str and not isinstance(value, kind):
        raise ValueError(f"Expected {kind.__name__} or its text value.")
    return kind(value)
