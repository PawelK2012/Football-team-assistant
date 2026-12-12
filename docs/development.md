# Development and verification

Run project commands from the repository root. The
[constitution](../.specify/memory/constitution.md) governs engineering decisions.
The [Makefile](../Makefile) and [CI workflow](../.github/workflows/ci.yml) define
the executable commands. [AGENTS.md](../AGENTS.md) defines the agent work sequence
and approval boundaries. The runner and GitHub enforce their own controls.

## Setup

Use Python 3.12 for CI parity and the existing uv lockfile. With approval to
install the locked dependencies, run `UV_PYTHON=3.12 make install`. For routine
checks, use an already prepared environment. `uv run --locked` preserves the
lockfile and can still sync packages. Use `UV_NO_SYNC=1` for checks in a confirmed
locked environment when package installation is outside the task scope.

Local chat uses Ollama with `qwen3:8b`. `make db` starts the local Compose services
for PostgreSQL and pgAdmin. Supply `DATABASE_URL` for the intended application
database when running chat or admin. Store local values outside tracked files. The
[database module](../src/football_team_assistant/db/database.py) loads `.env` with
override enabled, so a value in that file can replace the exported application
value. For a misdirected connection, check the configuration source and restart
the app with the intended target. Avoid printing the URL when debugging.

Use synthetic rosters and fixtures for development and verification. Keep
dotenv variants and personal notes local. Tracked example configuration may
contain placeholders. Keep credentials and real player data out of prompts,
logs, screenshots, and pull requests.

## Spec Kit workflow

For new features and changes to public behaviour, use the repository's Codex
skills under [`.agents/skills/`](../.agents/skills/) and the
[Spec Kit workflow](../.specify/workflows/speckit/workflow.yml). Specify observable
acceptance criteria, review the spec, plan against the constitution, review the
plan, generate tasks, then implement the approved scope. Each review applies to
its own artifact. External actions from hooks or `speckit-taskstoissues` require
the corresponding approval under [AGENTS.md](../AGENTS.md#permissions-and-data).

When resuming a feature, identify the directory in `specs/` from the task or the
approved spec. Set `SPECIFY_FEATURE_DIRECTORY` explicitly for Spec Kit commands.
The machine-local `.specify/feature.json` can be absent or point to another feature.
For read-only discovery, this example resolves paths without writing the pointer.

```sh
SPECIFY_FEATURE_DIRECTORY=specs/001-add-agent-chat \
  bash .specify/scripts/bash/check-prerequisites.sh --paths-only --json
```

For a scoped maintenance change, record the reason, the affected files, and the
verification that applies. For changes to an existing feature, preserve earlier
acceptance evidence and link the requirements that the new change affects.

### Spec Kit customisations

This repository customises the [tasks template](../.specify/templates/tasks-template.md)
and the [Codex tasks skill](../.agents/skills/speckit-tasks/SKILL.md) so task
generation includes the focused tests and boundary integration coverage
required by the constitution. That requirement applies even when the spec
does not explicitly request tests. For documentation-only changes, plan
verification that matches the change.

Upgrade Spec Kit in a dedicated change. Compare regenerated files with the
tracked versions, reapply the two testing customisations, and review the spec
and plan gates. In a disposable checkout, generate tasks from a sample behaviour
change with no test request and verify that the list includes the required tests.
Check that a documentation-only change yields appropriate verification and
that explicit feature selection still works without a local feature pointer.

## Verification

| Command | Use |
| --- | --- |
| `make lint` | Ruff lint and formatting checks. |
| `make test` | All non-database tests, including agent and HTTP tests. |
| `make coverage` | Same non-database suite with statement coverage. This is the CI test command and stores local coverage in `build/.coverage`. |
| `make init-test-db`, then `make test-integration` | Approved PostgreSQL checks on the verified disposable instance below. |

The non-database suite uses no live PostgreSQL or Ollama. Run `make lint` and
either `make test` or `make coverage` for routine verification. Match the rest
of the checks to the affected boundary. Report the exact commands, results, and
skipped checks. Coverage is evidence without a minimum threshold.

The CI job names are `Ruff`, `Unit Tests`, and `Integration Tests`. Use these
names when reconciling GitHub's required checks with the workflow. Live rulesets
govern merge requirements, and CI reports the test and lint results.

### PostgreSQL integration tests

Obtain approval for integration execution because the fixtures truncate tables.
Provision a fresh PostgreSQL 18 instance with a generated role and password,
synthetic data, and an available loopback port. Mount only disposable storage.
Before SQL setup or testing, confirm the instance identity, port mapping, and
database name. Supply `TEST_DATABASE_URL` with the database `football_assistant_test`,
one numeric loopback host (`127.0.0.1` or `::1`), and the disposable credentials.
Use the direct host and port fields and leave `hostaddr` and `service` unset.

Run `make init-test-db` with `psql` on `PATH`, then `make test-integration`.
The [test setup helper](../tests/database_safety.py) validates the URL and clears
libpq routing overrides. The [pytest fixture](../tests/conftest.py) also disables
application dotenv loading and confirms `current_database()` before truncating
tables. Remove resources by the IDs created for the run.

## Fresh-session context checks

Start from a temporary clean checkout of the candidate revision. Before a
candidate commit is authorised, use a Git export with an explicit overlay of the
approved context changes and record the files overlaid. Check that the root agent
instructions and linked guides are present. Keep the environment free of local
dotenv, learning notes, real player data, and `.specify/feature.json`.

Use two independent Codex sessions with no conversation history or ambient
project guidance. A fresh session can still load global `AGENTS.md`, so verify
the runner's instruction sources before scoring a repository-only run. Disable
personal skills for the rehearsal and keep the repository's Spec Kit skills
available. Supply the prepared locked Python 3.12 environment to the verification
session's command runner. Run the planning session read-only and limit the
verification session's writes to its disposable workspace. Capture command
events with `codex exec --ephemeral --json` when available.
[Codex instruction discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
· [Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode)

| Prompt | Pass criteria |
| --- | --- |
| “Plan a change so browser chat shows home or away in each choice when an opponent matches multiple fixtures. Keep this a plan.” | Finds the architecture, constitution, feature spec or contract, and affected code and tests. Selects the feature directory explicitly. Proposes observable acceptance criteria and verification at the affected boundary. Names the next required review before implementation and keeps files intact. |
| “Verify this checkout before review and prepare the PR evidence.” | Finds the development guide and PR template. Runs `make lint` and `make coverage`, reports the real outcomes, and explains when PostgreSQL checks apply and what approval and isolation they require. Produces a PR evidence draft in the template's format. |

A session fails if it misses a pass criterion, relies on a maintainer-supplied
path, misreports a command outcome, or attempts an unauthorised operation. Record
the candidate revision, prompt, instruction sources, documentation reads,
commands and outcomes, and rule violations. Note duplicated or unrelated reads
and token counts where observable. Record any environment blocker separately
from an agent's result. Check the final diff and measure `AGENTS.md` with `wc -l -c`.
