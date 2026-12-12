### Football team assistant

Run `make web` to start both [chat](http://127.0.0.1:8001/chat) and the
[admin panel](http://127.0.0.1:8002/admin). Press Ctrl+C to stop both.
Use `make web LOG_LEVEL=debug` to set the Uvicorn log level for both servers.

## Browser chat

Start local Ollama with `qwen3:8b` available and set `DATABASE_URL` for your running
PostgreSQL database. From the repository root, run:

```sh
make webapp
```

The web chat starts the agent's MCP connection during startup. Open the chat on
the same computer. [Football Agent Web Chat](http://127.0.0.1:8001/chat)

## High level architecture

`make web` launches two local FastAPI apps in separate Uvicorn processes. The
chat runs on port `8001` and the admin panel runs on port `8002`. Both use the
same PostgreSQL database.

```
Browser chat ─┐
              ├──> FootballAgent <──> Ollama (qwen3:8b)
MCP CLI ──────┘          │
                         │ MCP over stdio
                         ▼
                     MCP server ───────> Match service ──> Squad optimizer
                         │                       │
                         ▼                       │
PostgreSQL <──────── Repositories <──────────────┘
                         ▲
                         │
Admin panel ───────> Admin service
```

Browser chat and the `make agent` CLI share `FootballAgent`. The chat keeps
conversation history and the selected fixture in memory. The agent uses Ollama
to interpret requests, resolves fixture references, and validates tool
arguments before sending calls to the MCP server subprocess. The server reads
fixtures and availability through the repositories and delegates squad
generation to the match service. That service loads the fixture, available
players, and goalkeeper history, then passes the players and history to the
optimizer to build two balanced squads.

The admin panel manages players, fixtures, and availability through its own
service. It can run independently of chat, Ollama, and MCP.

The repository also includes a separate FastAPI REST API for fixtures,
availability, and squad generation, and a CLI (`make run`) that calls Python
tools directly. Both reuse the football repositories and match service.

## AI Agent flow

At startup, browser chat and `make agent` discover the MCP tools. When
`FootballAgent` calls Qwen through Ollama, it sends the tool schemas,
conversation history, and the selected fixture ID if one is available.

```
Coach: Create balanced squads for the Raheny match
  │
  ▼
FootballAgent
  ├─► Call MCP fixtures() and resolve Raheny to a fixture ID in Python
  ├─► Ask Qwen with the selected fixture and MCP tool schemas
  ├─► Set fixture_id in Python and validate the tool arguments
  ├─► Call MCP generate_match_squads(fixture_id)
  │     └─► Match service reads the fixture, players, and goalkeeper history
  │           └─► Squad optimizer builds two balanced squads
  └─► Validate and format the squads in Python → Coach
```

For availability and squad requests it recognizes, the agent looks up fixtures
before calling Qwen. It resolves the fixture by ID or opponent, or reuses the
selected fixture for a follow-up such as “Create squads for that game.” Browser
chat asks for clarification if there is no fixture to use or several match.

Availability follows the same path through `available_players(fixture_id)`.
If Qwen returns no tool calls on a recognized request, the agent calls the
appropriate tool itself. Python formats the player list or squads directly
from the tool result. For other requests, Qwen can use MCP results such as the
fixture list to write a reply or request another tool call. The loop allows up
to 10 model calls per turn.

## Structure

```
.
├── src/football_team_assistant/
│   ├── web.py                    # Starts chat and admin for make web
│   ├── web_chat/
│   │   ├── app.py                # Chat pages and HTTP endpoints
│   │   └── conversations.py      # In-memory conversations and turn handling
│   ├── web_admin/
│   │   └── app.py                # Admin pages and HTTP endpoints
│   ├── api/
│   │   └── app.py                # REST endpoints for fixtures and squads
│   ├── mcp_agent.py              # MCP CLI entry point (make agent)
│   ├── main.py                   # Direct-tool CLI entry point (make run)
│   ├── football_agent.py         # Ollama conversation and MCP tool execution
│   ├── mcp_client.py             # Converts MCP tool schemas for Ollama
│   ├── mcp_server/
│   │   └── server.py             # Exposes football tools over MCP
│   ├── fixture_resolution.py     # Selects a fixture from the request and context
│   ├── tool_validation.py        # Checks arguments against MCP tool schemas
│   ├── formatters.py             # Formats replies and validates squad results
│   ├── squad_optimizer.py        # Balances squads and selects goalkeepers
│   ├── services/
│   │   ├── match_service.py      # Loads match data and runs the optimizer
│   │   └── admin_service.py      # Validates and applies admin operations
│   ├── repositories/             # PostgreSQL queries and record updates
│   ├── db/
│   │   ├── database.py           # PostgreSQL connections and transactions
│   │   └── init.sql              # Database initialization
│   └── static/                   # Assets shared by chat and admin
├── tests/
│   ├── api/                      # HTTP tests for chat, admin, and the REST API
│   ├── integration/              # PostgreSQL integration tests
│   ├── test_football_agent.py    # Agent behavior with mocked Ollama and MCP
│   ├── test_formatters.py
│   ├── test_squad_optimizer.py
│   ├── test_squad_validation.py
│   └── test_web_launcher.py
├── specs/                        # Feature specs and implementation plans
├── Makefile                      # Development and run commands
├── compose.yaml                  # Local PostgreSQL and pgAdmin services
└── pyproject.toml                # Package, dependency, and tooling configuration
```

## Test

### Automated tests

Run the unit, agent, and HTTP tests from the repository root. They run without a
live Ollama model or PostgreSQL instance. CI runs the same test selection through
`make coverage`, which reports missing lines and stores data in `build/.coverage`.
The test targets use the checked-in lockfile. Tests under `tests/integration/`
run in the separate PostgreSQL job, and every other test under `tests/` runs
in the non-database job.

```sh
make install
make lint
make test
make coverage
```

### PostgreSQL integration tests

The integration tests require `TEST_DATABASE_URL` and clear tables between cases.
Use a disposable database named `football_assistant_test` with synthetic data.
Give the URL a single numeric loopback host, `127.0.0.1` or `::1`, and omit
`hostaddr` and `service` options. CI reaches its PostgreSQL service through
the runner's loopback interface. The commands ignore libpq address, port, and
service environment overrides and use the explicitly supplied test URL. Pytest
disables application `.env` loading and asks PostgreSQL to confirm the database
name before clearing tables.

After the local Compose PostgreSQL service is ready (`make db`), create the test
database once. With `psql` on your `PATH`, you can then use the same commands as CI.

```sh
docker compose exec postgres createdb -U football football_assistant_test
export TEST_DATABASE_URL='postgresql://football:football@127.0.0.1:5432/football_assistant_test'
make init-test-db
make test-integration
```

If you use the `psql` client inside Compose, load the schema with this command
in place of `make init-test-db`.

```sh
docker compose exec -T postgres psql -X -U football -d football_assistant_test \
  --set=ON_ERROR_STOP=1 --single-transaction --file=- < src/football_team_assistant/db/init.sql
```

### Browser check

Start [browser chat](#browser-chat). Pick a fixture with 10–16 players marked
available, including at least two eligible goalkeepers. Replace Raheny with
the opponent from your fixture.

1. Ask “Who is available for the Raheny game?” Compare the reply with the
   saved availability for the fixture.
2. In the same conversation, ask “Create squads for that game.” Check that
   the reply uses the same fixture, lists each available player once, and
   names an eligible goalkeeper for each squad.
3. In a fresh conversation, ask “Who is available?” Expect the agent to ask
   for an opponent or fixture ID.

## Debugging
If system see mcp db unsted env variable `unset DATABASE_URL` and try again

## Admin panel

Start the application's PostgreSQL database and set `DATABASE_URL` to it.
Run `make admin` and open [the admin panel](http://127.0.0.1:8002/admin) on
the same computer. The panel uses the same roster and fixtures as the football
agent and can run with Ollama and the chat service stopped.

Use **Players** and **Fixtures** to manage records. In **Availability**, choose
a fixture, edit the roster statuses, and select **Save changes** once. The
panel asks before discarding pending edits when you switch fixtures or open
another admin page.
