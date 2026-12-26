"""Academic services use the caller's database context for atomic operations."""


class RecordNotFoundError(LookupError):
    """The requested record does not exist."""


class CourseInUseError(ValueError):
    """Related records prevent course deletion."""
