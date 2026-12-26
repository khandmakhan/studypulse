"""Short-lived service calls and shared presentation helpers."""

import os
import sqlite3
from pathlib import Path
from typing import Callable

import streamlit as st

from studypulse.database import database
from studypulse.services import RecordNotFoundError


def call[T](operation: Callable[..., T], *args, **kwargs) -> T:
    path = Path(os.getenv("STUDYPULSE_DB", "studypulse.sqlite3")).expanduser()
    try:
        with database(path) as db:
            return operation(db, *args, **kwargs)
    except (ValueError, RecordNotFoundError) as error:
        st.error(str(error))
    except sqlite3.OperationalError:
        st.error(
            "Database unavailable. Check the folder and write permissions, close other writers and retry."
        )
    except sqlite3.IntegrityError:
        st.error(
            "Check the values and linked records, then retry. No changes were saved."
        )
    st.stop()


def save(message: str, operation: Callable, *args) -> None:
    call(operation, *args)
    st.session_state.notice = message
    st.session_state.revision = st.session_state.get("revision", 0) + 1
    st.rerun()


def confirm(key: str, label: str, operation: Callable, record_id) -> None:
    with st.expander("Delete record"):
        checked = st.checkbox(f"Confirm deletion of {label}", key=key + "_confirm")
        if (
            st.button("Delete permanently", disabled=not checked, key=key + "_delete")
            and checked
        ):
            save("Record deleted.", operation, record_id)


def percent(value: float | None) -> str:
    return "No goal set" if value is None else f"{value:.1f}%"


def cards(values: dict) -> None:
    for column, (label, value) in zip(st.columns(len(values)), values.items()):
        column.metric(label, value, border=True)


def table(rows: list[dict], empty: str) -> None:
    if rows:
        st.dataframe(rows, hide_index=True, width="stretch")
    else:
        st.info(empty)
