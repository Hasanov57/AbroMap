"""Prepare the database at startup: migrations, field catalog and the official sample.

``--once`` runs a single attempt and reports the outcome in its exit code, so start.sh can
tell a database outage (start the API anyway) from a broken migration (fail the deploy).
Without it, the command keeps retrying until the database is back.
"""

import argparse
import subprocess
import sys
import time
from collections.abc import Callable

from sqlalchemy import text
from sqlalchemy.exc import InterfaceError, OperationalError

from app.db import engine

DATABASE_UNAVAILABLE = 75
STEP_FAILED = 1
FIRST_WAIT_SECONDS = 15
MAX_WAIT_SECONDS = 300

STEPS: tuple[list[str], ...] = (
    [sys.executable, "-m", "alembic", "upgrade", "head"],
    [sys.executable, "-m", "scripts.import_fields"],
    [sys.executable, "-m", "scripts.import_universities", "--dump", "data/ror_official_sample.json",
     "--execute", "--source-version", "v2.15"],
    [sys.executable, "-m", "scripts.import_official_sample", "--execute"],
)


def check_database() -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))


def run_once() -> int:
    try:
        check_database()
    except (OperationalError, InterfaceError) as error:
        # The driver message can name the host, so log only the error type.
        print(f"bootstrap: database unavailable ({type(error).__name__}). "
              "Check that the Supabase project is not paused and that DATABASE_URL is correct.", flush=True)
        return DATABASE_UNAVAILABLE
    for step in STEPS:
        if subprocess.run(step).returncode:
            print(f"bootstrap: step failed: {' '.join(step[1:])}", flush=True)
            return STEP_FAILED
    print("bootstrap: database ready", flush=True)
    return 0


def run_until_ready(sleep: Callable[[float], None] = time.sleep) -> None:
    wait = FIRST_WAIT_SECONDS
    while run_once() != 0:
        sleep(wait)
        wait = min(wait * 2, MAX_WAIT_SECONDS)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Run one attempt and exit with its status")
    if parser.parse_args().once:
        return run_once()
    run_until_ready()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
