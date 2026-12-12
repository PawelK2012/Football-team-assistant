import pytest

from tests.database_safety import (
    LIBPQ_ENDPOINT_OVERRIDES,
    TEST_DATABASE_NAME,
    validated_test_database_url,
)


def pytest_configure(config: pytest.Config) -> None:
    environment = pytest.MonkeyPatch()
    config.add_cleanup(environment.undo)
    # Apply before collection, when test modules may import the application database module.
    environment.setenv("PYTHON_DOTENV_DISABLED", "1")
    environment.delenv("DATABASE_URL", raising=False)


@pytest.fixture
def clean_database(monkeypatch: pytest.MonkeyPatch) -> None:
    try:
        test_url = validated_test_database_url()
    except ValueError as error:
        pytest.fail(str(error), pytrace=False)

    from football_team_assistant.db.database import get_connection

    for variable in LIBPQ_ENDPOINT_OVERRIDES:
        monkeypatch.delenv(variable, raising=False)
    monkeypatch.setenv("DATABASE_URL", test_url)
    with get_connection() as connection, connection.cursor() as cursor:
        cursor.execute("SELECT current_database()")
        if cursor.fetchone() != (TEST_DATABASE_NAME,):
            pytest.fail(
                f"Refusing to clean a database other than {TEST_DATABASE_NAME}.", pytrace=False
            )

        cursor.execute(
            """
            TRUNCATE TABLE
                goalkeeper_history,
                availability,
                fixtures,
                players
            RESTART IDENTITY CASCADE
            """
        )


@pytest.fixture
def sample_squads():
    return {
        "fixture": {
            "id": 6,
            "date": "2026-11-08",
            "opponent": "Verona FC",
            "home": True,
        },
        "squad_a": [
            {
                "id": 1,
                "name": "MrX",
                "rating": 4.5,
                "can_play_goalkeeper": True,
            },
            {
                "id": 2,
                "name": "MrY",
                "rating": 4.5,
                "can_play_goalkeeper": True,
            },
            {
                "id": 3,
                "name": "Orangutan",
                "rating": 6.0,
                "can_play_goalkeeper": True,
            },
        ],
        "squad_b": [
            {
                "id": 7,
                "name": "MBape",
                "rating": 6.0,
                "can_play_goalkeeper": True,
            },
            {
                "id": 8,
                "name": "Adele",
                "rating": 5.5,
                "can_play_goalkeeper": True,
            },
        ],
        "goalkeeper_a": {
            "id": 3,
            "name": "Johny",
            "rating": 6.0,
            "can_play_goalkeeper": True,
        },
        "goalkeeper_b": {
            "id": 7,
            "name": "Diebre",
            "rating": 6.0,
            "can_play_goalkeeper": True,
        },
        "average_rating_a": 5.0,
        "average_rating_b": 5.75,
        "balance_difference": 0.75,
    }
