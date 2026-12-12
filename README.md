# Football Team Assistant

A youth football team assistant for fixture lookup, player availability, and
balanced squad planning. Browser chat uses local Ollama and MCP. The admin
panel manages players, fixtures, and availability in PostgreSQL.

## Quick start

See the [development setup](docs/development.md#setup) for Python, locked
installation, and application configuration. Start a local PostgreSQL instance
and set the application `DATABASE_URL`. For chat, start Ollama with `qwen3:8b`.
Use a synthetic roster when exploring the application.

```sh
make web
```

This starts the local [chat](http://127.0.0.1:8001/chat) and
[admin panel](http://127.0.0.1:8002/admin). Use Ctrl+C to stop both servers.
Set `LOG_LEVEL=debug` on the Make invocation to change the log level.

## Browser chat

Use `make webapp` to start chat by itself. Chat starts its MCP connection during
startup. Ask which synthetic players are available for a fixture, then ask for
squads for that game. The second answer should use the same fixture and assign
one eligible goalkeeper to each squad.

## Admin panel

Use `make admin` to start admin by itself. Ollama and chat can be stopped. Use
**Players** and **Fixtures** to manage records. Under **Availability**, choose a
fixture, edit the roster statuses, and save the changes together.

## Architecture and development

- [Architecture guide](docs/architecture.md) covers the entry points, agent and
  MCP flow, data access, and squad rules.
- [Development guide](docs/development.md) covers Spec Kit, locked setup,
  verification, and contributor evidence.
- [AGENTS.md](AGENTS.md) is the starting guide for coding agents.

## Verification

Use the [verification commands](docs/development.md#verification) for Ruff, the
non-database tests, and CI-equivalent coverage.

### PostgreSQL integration tests

Follow the [disposable PostgreSQL procedure](docs/development.md#postgresql-integration-tests)
for test database setup, approval, and execution.
