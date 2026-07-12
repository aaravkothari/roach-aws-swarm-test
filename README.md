# Swarm Brief

`swarm-brief` is a learning project for a durable, cited multi-agent research swarm built
around CockroachDB and AWS. The current repository contains **Phase 0 only**: typed settings,
the full relational/vector schema, Alembic migration support, and schema tests. It intentionally
does not yet contain API routes, agent prompts, orchestration workers, or AWS infrastructure.

## Why CockroachDB is central

The schema persists the run, task graph, agent assignments, attempts, messages, evidence,
citations, semantic findings, and final brief. Important workflow state is never intended to live
only in a Python process. `document_chunks` and `findings` use `VECTOR(1024)` columns and
CockroachDB cosine vector indexes prefixed by `workspace_id`.

## Prerequisites

- Python 3.12 or newer (the project targets 3.12; newer compatible versions are fine locally)
- `uv` or `pip`
- A local or CockroachDB Cloud cluster
- CockroachDB vector indexes enabled by a cluster administrator

## Install

Using `uv`:

```bash
uv sync --extra dev
```

Using `pip`:

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
```

Copy `.env.example` to `.env` and change only local values. Never commit `.env` or a Cloud
connection string.

## Create a local database

If the CockroachDB CLI is installed, start a disposable single-node cluster:

```bash
cockroach start-single-node --insecure --listen-addr=localhost:26257 --http-addr=localhost:8080
cockroach sql --insecure --execute="CREATE DATABASE IF NOT EXISTS swarm_brief"
cockroach sql --insecure --execute="SET CLUSTER SETTING feature.vector_index.enabled = true"
```

Set the connection in `.env`:

```dotenv
COCKROACH_DATABASE_URL=cockroachdb+psycopg://root@localhost:26257/swarm_brief?sslmode=disable
```

Apply the migration:

```bash
uv run alembic upgrade head
```

The vector feature setting is deliberately not changed by Alembic. Cluster settings require
administrative authority and should be explicit infrastructure setup, not an application-schema
side effect.

## Migrate CockroachDB Cloud

1. Create a learning/staging cluster in CockroachDB Cloud.
2. Create separate migration and runtime SQL users.
3. As a cluster administrator, enable vector indexes if the cluster does not already have them:

   ```sql
   SET CLUSTER SETTING feature.vector_index.enabled = true;
   ```

4. Put the migration user's `verify-full` SQLAlchemy URL in your untracked `.env`:

   ```dotenv
   COCKROACH_DATABASE_URL=cockroachdb+psycopg://migration_user:REDACTED@HOST:26257/swarm_brief?sslmode=verify-full
   ```

5. Run:

   ```bash
   uv run alembic upgrade head
   uv run alembic current
   ```

Use the restricted runtime user for the future application. The Managed MCP connection is
separate from this SQL URL and is not needed to run migrations.

## Tests

Unit tests inspect the complete metadata, constraints, vector dimensions, and CockroachDB vector
index migration contract without requiring cloud services:

```bash
uv run pytest tests/unit
```

The integration test applies migrations to a **disposable** CockroachDB database, inserts a
1,024-dimensional vector, and verifies cosine self-distance:

```bash
TEST_DATABASE_URL="cockroachdb+psycopg://.../disposable_db?sslmode=verify-full" \
  uv run pytest -m integration
```

Integration tests skip automatically when `TEST_DATABASE_URL` is absent.

## Schema groups

- Ownership and sources: `workspaces`, `swarm_runs`, `documents`, `run_documents`,
  `document_chunks`
- Orchestration: `agents`, `tasks`, `task_dependencies`, `task_assignments`, `task_attempts`,
  `outbox_events`, `run_events`
- Evidence and memory: `agent_messages`, `findings`, `claims`, `citations`, `retrieval_events`
- Output: `briefs`

## Current boundary

This foundation stops before Phase 1. The next vertical slice should add the FastAPI/Jinja UI,
TXT/Markdown ingestion, deterministic service interfaces, coordinator, two research tasks,
CockroachDB retrieval, synthesis, and a resumable local worker.
