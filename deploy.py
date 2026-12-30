"""Local mini-pipeline: check the code on the PC, then copy it to the Pi.

Steps: flake8 -> pytest -> scp. The first failed step stops the pipeline,
and deploy.py itself exits with a non-zero code.

Usage:
    $env:DEPLOY_TARGET = "user@host:~/sensors"
    python deploy.py
"""

import subprocess
import sys
from pathlib import Path
import os

PROJECT_DIR = Path(__file__).resolve().parent
DEPLOY_TARGET = os.environ.get("DEPLOY_TARGET")


FILES: list[str] = [
    "sensor_server.py",
    "bmp280_read.py",
    "bmp280_convert.py",
    "bmp280_check.py",
    "aht20_read.py",
    "aht20_convert.py",
]


def run_step(name: str, command: list[str]) -> None:
    """Run one pipeline step in PROJECT_DIR; stop the whole script if it fails."""
    print(f"=== {name} ===")
    result = subprocess.run([*command], cwd=PROJECT_DIR)
    if result.returncode != 0:
        print(f"FAILED: {name}")
        sys.exit(result.returncode)


def main() -> None:
    run_step("flake8", [sys.executable, "-m", "flake8", *FILES])
    run_step("pytest", [sys.executable, "-m", "pytest"])
    run_step("scp", ["scp", *FILES, DEPLOY_TARGET])
    print("Deployed")


if __name__ == "__main__":
    if DEPLOY_TARGET is None:
        sys.exit("DEPLOY_TARGET is not set, example: user@host:~/sensors")
    main()
