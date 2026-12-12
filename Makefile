UV := uv --config-file ./uv.toml
TEST_RUN := $(UV) run --locked --no-env-file
PYTEST := $(TEST_RUN) pytest
NON_DATABASE_TESTS := tests --ignore=tests/integration
CHAT_APP := football_team_assistant.web_chat.app:app
ADMIN_APP := football_team_assistant.web_admin.app:app
CHAT_PORT := 8001
ADMIN_PORT := 8002
WEB_FLAGS := --host 127.0.0.1 --workers 1 --no-proxy-headers --no-access-log
LOG_LEVEL ?=debug

.PHONY: install test test-integration init-test-db coverage lint run webapp admin web

install:
	$(UV) sync --locked

test:
	$(PYTEST) -v $(NON_DATABASE_TESTS)

test-integration:
	$(PYTEST) -v tests/integration

init-test-db:
	$(TEST_RUN) python -m tests.database_safety

coverage:
	mkdir -p build
	COVERAGE_FILE=build/.coverage $(PYTEST) -v --cov --cov-report=term-missing $(NON_DATABASE_TESTS)

run:
	uv --config-file ./uv.toml run python -m football_team_assistant.main

server:
	uvicorn api.app:app --reload

webapp:
	$(UV) run --locked uvicorn $(CHAT_APP) --port $(CHAT_PORT) $(WEB_FLAGS)

admin:
	$(UV) run --locked uvicorn $(ADMIN_APP) --port $(ADMIN_PORT) $(WEB_FLAGS)

web:
	$(UV) run --locked python -m football_team_assistant.web \
		$(CHAT_APP) $(CHAT_PORT) $(ADMIN_APP) $(ADMIN_PORT) \
		$(WEB_FLAGS) $(if $(LOG_LEVEL),--log-level "$(LOG_LEVEL)")

client:
	uv run python -m football_team_assistant.mcp_client

agent:
	uv run python -m football_team_assistant.mcp_agent
lint:
	$(UV) run --locked ruff check .
	$(UV) run --locked ruff format --check .

format:
	$(UV) run ruff check --fix .
	$(UV) run ruff format .

db:
	docker compose up -d
