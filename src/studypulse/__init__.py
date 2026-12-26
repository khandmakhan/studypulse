"""StudyPulse console launcher."""

import subprocess
import sys
from pathlib import Path


def main() -> None:
    app = Path(__file__).with_name("app.py")
    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(app),
        "--server.address=127.0.0.1",
        "--server.headless=true",
        *sys.argv[1:],
    ]
    raise SystemExit(subprocess.call(command))
