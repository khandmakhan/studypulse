from collections.abc import Iterator
from pathlib import Path
from sqlite3 import Connection

import pytest

from studypulse.database import database
from studypulse.services.courses import create_course


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "test.sqlite3"


@pytest.fixture
def db(db_path: Path) -> Iterator[Connection]:
    with database(db_path) as connection:
        yield connection


@pytest.fixture
def course(db: Connection) -> int:
    return create_course(db, "Algebra").id


@pytest.fixture
def other(db: Connection) -> int:
    return create_course(db, "History").id
