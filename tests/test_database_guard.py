import os
from unittest.mock import MagicMock, call

import pytest

from football_team_assistant.db import database
from tests import database_safety

TEST_URL = "postgresql://127.0.0.1/football_assistant_test"
ROUTING_ENVIRONMENT = {"PGHOSTADDR": "192.0.2.1", "PGPORT": "5433", "PGSERVICE": "example"}


@pytest.fixture
def fake_database(monkeypatch: pytest.MonkeyPatch) -> tuple[MagicMock, MagicMock]:
    connect = MagicMock()
    connection = connect.return_value.__enter__.return_value
    cursor = connection.cursor.return_value.__enter__.return_value
    monkeypatch.setattr(database, "get_connection", connect)
    return connect, cursor


def test_pytest_disables_application_database_configuration() -> None:
    assert os.environ.get("PYTHON_DOTENV_DISABLED") == "1"
    with pytest.raises(database.DatabaseConfigurationError):
        database.database_url()


@pytest.mark.parametrize(
    ("test_url", "message"),
    [
        (None, "Set TEST_DATABASE_URL"),
        ("postgresql:///%XX", "must be a valid PostgreSQL connection string"),
        ("host=127.0.0.1", "must name football_assistant_test explicitly"),
        ("dbname=football_assistant", "must name football_assistant_test explicitly"),
        ("postgresql:///football_assistant_test", "must use a single loopback host"),
        ("postgresql://localhost/football_assistant_test", "must use a single loopback host"),
        ("postgresql://192.0.2.1/football_assistant_test", "must use a single loopback host"),
        (
            "postgresql://127.0.0.1,192.0.2.1/football_assistant_test",
            "must use a single loopback host",
        ),
        ("host=/tmp dbname=football_assistant_test", "must use a single loopback host"),
        (f"{TEST_URL}?hostaddr=192.0.2.1", "must omit hostaddr and service overrides"),
        (f"{TEST_URL}?service=example", "must omit hostaddr and service overrides"),
        (f"{TEST_URL}?port=5432,5433", "must use a single valid port"),
        (f"{TEST_URL}?port=65536", "must use a single valid port"),
    ],
)
def test_unsafe_database_config_is_rejected_before_connection(
    request: pytest.FixtureRequest,
    monkeypatch: pytest.MonkeyPatch,
    fake_database: tuple[MagicMock, MagicMock],
    test_url: str | None,
    message: str,
) -> None:
    if test_url is None:
        monkeypatch.delenv("TEST_DATABASE_URL", raising=False)
    else:
        monkeypatch.setenv("TEST_DATABASE_URL", test_url)
    monkeypatch.setenv("DATABASE_URL", "dbname=football_assistant")
    connect, _ = fake_database

    with pytest.raises(pytest.fail.Exception, match=message):
        request.getfixturevalue("clean_database")

    connect.assert_not_called()


def test_unexpected_database_identity_is_rejected_before_cleanup(
    request: pytest.FixtureRequest,
    monkeypatch: pytest.MonkeyPatch,
    fake_database: tuple[MagicMock, MagicMock],
) -> None:
    monkeypatch.setenv("TEST_DATABASE_URL", TEST_URL)
    _, cursor = fake_database
    cursor.fetchone.return_value = ("another_test",)

    with pytest.raises(pytest.fail.Exception, match="Refusing to clean a database"):
        request.getfixturevalue("clean_database")

    cursor.execute.assert_called_once_with("SELECT current_database()")


@pytest.mark.parametrize("test_url", [TEST_URL, "postgresql://[::1]:5433/football_assistant_test"])
def test_confirmed_test_database_can_be_cleaned(
    request: pytest.FixtureRequest,
    monkeypatch: pytest.MonkeyPatch,
    fake_database: tuple[MagicMock, MagicMock],
    test_url: str,
) -> None:
    monkeypatch.setenv("TEST_DATABASE_URL", test_url)
    for variable, value in ROUTING_ENVIRONMENT.items():
        monkeypatch.setenv(variable, value)
    _, cursor = fake_database
    cursor.fetchone.return_value = ("football_assistant_test",)

    request.getfixturevalue("clean_database")

    assert database.database_url() == test_url
    assert ROUTING_ENVIRONMENT.keys().isdisjoint(os.environ)
    identity_check, cleanup = cursor.execute.call_args_list
    assert identity_check == call("SELECT current_database()")
    assert cleanup.args[0].lstrip().startswith("TRUNCATE TABLE")


def test_schema_initialization_rejects_unsafe_endpoint(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_DATABASE_URL", f"{TEST_URL}?hostaddr=192.0.2.1")
    run = MagicMock()
    monkeypatch.setattr(database_safety.subprocess, "run", run)

    assert database_safety.initialize_test_schema() == 2
    run.assert_not_called()


def test_schema_initialization_propagates_psql_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_DATABASE_URL", TEST_URL)
    for variable, value in ROUTING_ENVIRONMENT.items():
        monkeypatch.setenv(variable, value)
    run = MagicMock()
    run.return_value.returncode = 3
    monkeypatch.setattr(database_safety.subprocess, "run", run)

    assert database_safety.initialize_test_schema() == 3
    (command,) = run.call_args.args
    assert command[0] == "psql"
    assert "--set=ON_ERROR_STOP=1" in command
    assert "--single-transaction" in command
    assert command[command.index("--dbname") + 1] == TEST_URL
    assert ROUTING_ENVIRONMENT.keys().isdisjoint(run.call_args.kwargs["env"])
