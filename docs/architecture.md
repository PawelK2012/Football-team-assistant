# Application architecture

Football Team Assistant serves one youth football team. Use this guide to locate
the code and tests for a task. Source and tests establish current behaviour.
Approved feature specs and contracts establish the behaviour a change should deliver.

## Runtime paths

```text
Browser chat and MCP CLI → FootballAgent → local Ollama
                                   └──→ MCP over stdio → match service → squad optimizer
                                              └──→ repositories → PostgreSQL
Browser admin → admin service ───────────────────→ repositories → PostgreSQL
```

| Area | Where to start |
| --- | --- |
| Browser chat | [`web_chat/app.py`](../src/football_team_assistant/web_chat/app.py) serves the UI and endpoints. [`conversations.py`](../src/football_team_assistant/web_chat/conversations.py) owns per-conversation state, turn deadlines, and request replay. [`tests/api/test_web_chat.py`](../tests/api/test_web_chat.py) covers the HTTP boundary. |
| Agent and MCP CLI | [`football_agent.py`](../src/football_team_assistant/football_agent.py) owns the Ollama turn and MCP calls. [`mcp_agent.py`](../src/football_team_assistant/mcp_agent.py) uses the same agent. See [`tests/test_football_agent.py`](../tests/test_football_agent.py) for scripted model and tool responses. |
| MCP protocol | [`mcp_server/server.py`](../src/football_team_assistant/mcp_server/server.py) exposes fixtures, available players, and squad generation. [`mcp_client.py`](../src/football_team_assistant/mcp_client.py) adapts tool schemas, and [`tool_validation.py`](../src/football_team_assistant/tool_validation.py) validates model-generated arguments. |
| Browser admin | [`web_admin/app.py`](../src/football_team_assistant/web_admin/app.py) and [`services/admin_service.py`](../src/football_team_assistant/services/admin_service.py) handle players, fixtures, and batch availability. The admin path runs independently of Ollama and MCP. |
| REST and direct-tool CLI | [`api/app.py`](../src/football_team_assistant/api/app.py) is a separate FastAPI app. [`main.py`](../src/football_team_assistant/main.py) starts the direct-tool CLI, which has its own agent loop. Both paths reuse football data and squad logic. |
| Persistence | [`repositories/`](../src/football_team_assistant/repositories/) owns SQL access. [`db/init.sql`](../src/football_team_assistant/db/init.sql) defines the schema. [`tests/integration/`](../tests/integration/) exercises PostgreSQL operations. |

## Fixture and squad behaviour

- **Fixture context.** [`fixture_resolution.py`](../src/football_team_assistant/fixture_resolution.py)
  handles explicit IDs, opponent matching, and ambiguous references. The agent
  retains the selected fixture for follow-ups. For clarification changes, trace
  the turn through `football_agent.py` and the chat conversation handler, then
  inspect [`tests/test_fixture_resolution.py`](../tests/test_fixture_resolution.py)
  and the agent and HTTP tests.
- **Grounded replies.** The agent checks MCP arguments and formats availability
  and squad results in Python. Browser chat also has an explicit fixture availability
  action that can bypass the model. The settings route and rating-display preference
  live in the current chat app and its static assets.
- **Squads.** [`services/match_service.py`](../src/football_team_assistant/services/match_service.py)
  loads the available roster and goalkeeper history.
  [`squad_optimizer.py`](../src/football_team_assistant/squad_optimizer.py) assigns
  10–16 players to two balanced squads with an eligible goalkeeper on each side.
  Ratings use half-point increments from 1.0 to 6.0. Goalkeeper selection first
  favours fewer appearances, then an earlier last appearance.

## Feature specifications

[Browser chat](../specs/001-add-agent-chat/spec.md) and
[browser admin](../specs/002-add-admin-panel/spec.md) contain the original
feature scope, contracts, implementation plans, and dated verification.
The [original chat contract](../specs/001-add-agent-chat/contracts/browser-chat.md)
predates the fixture availability action and settings route. For a change to
those paths, inspect the current routes and tests and specify the intended change.

See the [constitution](../.specify/memory/constitution.md) for cross-interface
behaviour requirements. See the [development guide](development.md) for setup,
feature selection, and verification.
