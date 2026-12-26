import sys
from pathlib import Path
from unittest.mock import patch

import pytest

import studypulse


def test_local_launcher_forwards_arguments_and_exit_code(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["studypulse", "--server.port=8765"])
    with patch("studypulse.subprocess.call", return_value=7) as launch:
        with pytest.raises(SystemExit) as exit_info:
            studypulse.main()
    assert exit_info.value.code == 7
    launch.assert_called_once_with(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            str(Path(studypulse.__file__).with_name("app.py")),
            "--server.address=127.0.0.1",
            "--server.headless=true",
            "--server.port=8765",
        ]
    )
