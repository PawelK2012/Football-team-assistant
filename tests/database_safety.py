import os
import re
import subprocess
import sys
from pathlib import Path

from psycopg import ProgrammingError
from psycopg.conninfo import conninfo_to_dict

TEST_DATABASE_NAME = "football_assistant_test"
LIBPQ_ENDPOINT_OVERRIDES = ("PGHOSTADDR", "PGPORT", "PGSERVICE")


def validated_test_database_url() -> str:
    test_url = os.environ.get("TEST_DATABASE_URL", "").strip()
    if not test_url:
        raise ValueError("Set TEST_DATABASE_URL to your disposable PostgreSQL database.")

    try:
        parameters = conninfo_to_dict(test_url)
    except ProgrammingError:
        raise ValueError(
            "TEST_DATABASE_URL must be a valid PostgreSQL connection string."
        ) from None

    if parameters.get("dbname") != TEST_DATABASE_NAME:
        raise ValueError(f"TEST_DATABASE_URL must name {TEST_DATABASE_NAME} explicitly.")
    if parameters.get("host") not in {"127.0.0.1", "::1"}:
        raise ValueError("TEST_DATABASE_URL must use a single loopback host (127.0.0.1 or ::1).")
    if "hostaddr" in parameters or "service" in parameters:
        raise ValueError("TEST_DATABASE_URL must omit hostaddr and service overrides.")

    port = parameters.get("port", "5432")
    if not re.fullmatch(r"[0-9]{1,5}", port) or not 1 <= int(port) <= 65535:
        raise ValueError("TEST_DATABASE_URL must use a single valid port.")

    return test_url


def initialize_test_schema() -> int:
    try:
        test_url = validated_test_database_url()
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2

    schema = Path(__file__).resolve().parents[1] / "src/football_team_assistant/db/init.sql"
    environment = {
        name: value for name, value in os.environ.items() if name not in LIBPQ_ENDPOINT_OVERRIDES
    }
    return subprocess.run(
        [
            "psql",
            "-X",
            "--no-password",
            "--set=ON_ERROR_STOP=1",
            "--single-transaction",
            "--dbname",
            test_url,
            "--file",
            str(schema),
        ],
        env=environment,
        check=False,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(initialize_test_schema())
