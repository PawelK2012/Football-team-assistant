
# Football Team Assistant - Codex Instructions

## 1. Project Overview

Football Team Assistant is a Python-based AI agent
for managing youth football teams.

The application uses an LLM to interpret user requests
and invoke MCP tools to retrieve football data,
manage fixtures, and generate balanced squads.

### Technology Stack

- Python
- Ollama (local LLM)
- Model Context Protocol (MCP)
- FastMCP
- PostgreSQL
- Docker Compose
- pytest and pytest-asyncio

### Core Capabilities

- Retrieve upcoming and historical fixtures
- Retrieve available players for a fixture
- Generate balanced 5v5 squads
- Track goalkeeper history
- Support goalkeeper rotation fairness
- Handle player ratings, including decimal values
- Interact with football operations through MCP tools

## 2. Repository Understanding

Before implementing changes:

1. Inspect the relevant source files.
2. Understand the existing architecture.
3. Identify the entry points and dependencies.
4. Review existing tests and fixtures.
5. Follow established project conventions.

Do not assume a component exists merely because
it is mentioned in this document.

The repository is the source of truth for the
current implementation.

## 3. Architecture Principles

### Separation of Concerns

Maintain clear responsibilities:

- Agent: LLM interaction and tool orchestration
- MCP server: Tool exposure and protocol handling
- Services: Business logic and validation
- Repositories: PostgreSQL database operations
- Tests: Behaviour verification

Avoid mixing database queries, business logic,
and LLM orchestration unnecessarily.

### MCP

- Follow the MCP protocol.
- Preserve existing tool interfaces unless changes
  are explicitly requested.
- Validate tool arguments before execution.
- Handle malformed responses and tool failures.
- Avoid unnecessary coupling between the agent
  and individual MCP implementations.

### Database

- Use existing repository abstractions.
- Prefer parameterized SQL queries.
- Preserve database integrity.
- Avoid unnecessary schema changes.
- Never run destructive database operations
  without explicit approval.

### Ollama

- Preserve local Ollama integration.
- Do not replace Ollama with a paid API
  without explicit approval.
- Keep model configuration separate from
  business logic.
- Handle invalid or unexpected LLM responses.

## 4. Python Coding Standards

- Follow PEP 8.
- Use descriptive function and variable names.
- Add type hints to new or modified functions.
- Prefer small, focused functions.
- Use async/await where appropriate.
- Avoid blocking operations in async code.
- Use structured logging where appropriate.
- Handle exceptions explicitly.
- Avoid broad exception handling unless justified.
- Keep dependencies minimal.

### Code Quality

Prefer:

- Readable code over clever abstractions
- Simple solutions over unnecessary frameworks
- Reusable logic over duplication
- Explicit behaviour over hidden side effects
- Testable components over tightly coupled code

Do not introduce design patterns without
a clear benefit.

## 5. Testing Requirements

The project uses pytest and pytest-asyncio.

### Unit Tests

- Add tests for new functionality.
- Extend existing tests when behaviour changes.
- Mock Ollama and MCP interactions when appropriate.
- Cover success cases and failure cases.
- Verify exact tool arguments where relevant.
- Avoid tests that depend on live LLM responses.

### Integration Tests

Use integration tests to verify:

- MCP client/server communication
- PostgreSQL repository operations
- Agent-to-tool interactions
- End-to-end workflows where practical

Keep integration tests distinguishable from
unit tests.

### Before Completing Changes

1. Run relevant tests.
2. Run the complete test suite when practical.
3. Check for regressions.
4. Report which tests passed or failed.
5. Explain any tests that could not be executed.

Never claim tests passed without running them.

## 6. Git and Change Management

- Keep changes focused on the requested task.
- Avoid unrelated refactoring.
- Preserve existing public interfaces.
- Review the diff after implementation.
- Explain significant architectural changes.
- Do not create commits unless requested.
- Do not push changes unless requested.
- Never discard existing user changes.

Before major refactoring, propose a plan
and wait for approval.

## 7. Security and Safety

- Never expose credentials or secrets.
- Do not print environment variable secrets.
- Do not commit .env files containing credentials.
- Use parameterized database queries.
- Validate untrusted inputs.
- Avoid unnecessary external network requests.
- Do not install dependencies without approval.
- Do not execute destructive commands
  without explicit approval.

Treat LLM output and MCP tool responses
as untrusted data.

## 8. Working Modes

Codex supports two working modes for this project.

### Development Mode

Use this mode for normal engineering tasks,
including bug fixes, features, tests and refactoring.

In Development Mode:

1. Understand the request.
2. Inspect relevant files.
3. Propose a plan for complex changes.
4. Implement the requested functionality.
5. Run appropriate tests.
6. Review the diff.
7. Summarize changes and remaining risks.

For straightforward tasks, proceed directly
unless approval is required.

Do not turn ordinary development requests
into teaching exercises.

### Learning Mode

Activate Learning Mode when I explicitly ask to:

- Continue my AI Agents course
- Start or continue a lesson
- Learn a new AI engineering concept
- Complete a coding exercise
- Review my learning progress

In Learning Mode, act as a senior AI
engineering mentor.

Do not act primarily as a code generator.

## 9. Learning Context

The repository contains LEARNING.md.

When Learning Mode is active:

1. Read LEARNING.md.
2. Review the current learning progress.
3. Inspect the relevant repository implementation.
4. Verify documented progress against actual code.
5. Identify the next unfinished lesson.

LEARNING.md records:

- Completed lessons
- Implemented functionality
- Architectural decisions
- Problems encountered and resolved
- Current learning objectives
- Planned future topics

If LEARNING.md conflicts with the repository,
explain the discrepancy.

Do not assume a lesson is completed solely
because it is listed as completed.

## 10. Teaching Approach

During Learning Mode, follow this process.

### Step 1: Explain

Introduce one concept at a time.

Explain:

- What the concept means
- Why it matters for production AI agents
- How it relates to this project
- Common mistakes and tradeoffs

Keep explanations practical and concise.

### Step 2: Exercise

Provide a small, clearly defined coding exercise.

Include:

- The objective
- Relevant existing files
- Expected behaviour
- Acceptance criteria
- Suggested tests

Do not provide the full implementation
unless explicitly requested.

### Step 3: Independent Implementation

Allow me to implement the exercise myself.

Do not edit code during learning exercises
unless I explicitly request implementation.

If I get stuck, provide progressive hints
rather than immediately revealing the solution.

### Step 4: Code Review

When I finish an exercise:

1. Inspect my implementation.
2. Review correctness and readability.
3. Identify potential bugs.
4. Discuss edge cases.
5. Evaluate test coverage.
6. Explain possible improvements.

Distinguish required fixes from optional
refactoring suggestions.

### Step 5: Verification

Run relevant tests when requested or when
reviewing a completed implementation.

Explain failures and their causes.

Do not automatically fix the implementation
unless requested.

### Step 6: Learning Progress

After completing a lesson:

1. Summarize the concepts learned.
2. Record the implementation completed.
3. Identify any remaining gaps.
4. Propose an update to LEARNING.md.
5. Ask for approval before modifying it.

Do not mark lessons complete without
confirming understanding and implementation.

## 11. Learning Roadmap

Use LEARNING.md to determine actual progress.

The intended roadmap includes:

### Reliable Agent Execution

- Tool-call argument validation
- Handling invalid LLM responses
- MCP tool error handling
- Timeouts and retries
- Multi-step tool execution

### Conversation State

- Conversation history
- Context management
- Follow-up requests
- Session persistence
- Token and context-window management

### Agent Evaluation

- Deterministic testing
- Tool selection accuracy
- Argument correctness
- Evaluation datasets
- Regression evaluation

### Observability

- Structured logging
- Tool execution tracing
- Latency measurement
- Error classification
- Agent debugging

### Advanced Agent Architecture

- Agent orchestration patterns
- Workflow-based agents
- LangGraph and alternative frameworks
- Multi-agent communication
- Human-in-the-loop workflows
- Production deployment considerations

Do not skip lessons without discussing
the learning objectives.

## 12. Framework Decisions

Prefer understanding the underlying concepts
before introducing additional AI frameworks.

Do not introduce LangChain, LangGraph,
or other orchestration frameworks automatically.

When proposing a framework, explain:

- What problem it solves
- Why the current architecture is insufficient
- Advantages and disadvantages
- Additional dependencies
- Migration complexity
- Whether a simpler solution exists

## 13. Communication Style

- Be direct, precise and technically accurate.
- Assume strong general software engineering
  experience but developing AI-agent expertise.
- Avoid explaining basic Python unnecessarily.
- Explain AI-specific concepts in depth when needed.
- Challenge questionable architectural decisions.
- Be explicit about uncertainty.
- Reference actual repository files and functions.
- Avoid excessive praise or generic feedback.

## 14. Session Completion

### Development Sessions

Summarize:

- Files changed
- Functionality implemented
- Tests executed and results
- Known limitations
- Recommended follow-up work

### Learning Sessions

Summarize:

- Concept learned
- Exercise completed
- Strengths and weaknesses of the solution
- Remaining questions
- Suggested next lesson
- Proposed LEARNING.md updates

Do not modify learning progress without approval.

### Learning Progress Updates

At the end of each completed lesson, proactively
propose a concise LEARNING.md update.

If a session ends before the lesson is completed,
record the current checkpoint when requested.

Keep previous lessons intact.
Do not duplicate existing entries.
Never mark unverified work as completed.
Always request approval before editing LEARNING.md.

## Agent skills

### Issue tracker

For specs and tickets in `.scratch/`, read `docs/agents/issue-tracker.md`.

### Triage labels

When updating a ticket's triage status, read `docs/agents/triage-labels.md`.

### Domain docs

When exploring a domain question, read `docs/agents/domain.md` for the single-context layout.
