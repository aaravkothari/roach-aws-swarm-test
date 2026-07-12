from pgvector.sqlalchemy import VECTOR
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from swarm_brief.db import models  # noqa: F401
from swarm_brief.db.base import Base
from swarm_brief.db.models import VECTOR_DIMENSIONS

EXPECTED_TABLES = {
    "workspaces",
    "swarm_runs",
    "documents",
    "run_documents",
    "document_chunks",
    "agents",
    "tasks",
    "task_dependencies",
    "task_assignments",
    "task_attempts",
    "outbox_events",
    "run_events",
    "agent_messages",
    "findings",
    "claims",
    "citations",
    "briefs",
    "retrieval_events",
}


def test_complete_schema_is_registered() -> None:
    assert set(Base.metadata.tables) == EXPECTED_TABLES


def test_vector_columns_are_fixed_at_1024_dimensions() -> None:
    for table_name, column_name in (
        ("swarm_runs", "question_embedding"),
        ("document_chunks", "embedding"),
        ("findings", "embedding"),
    ):
        column_type = Base.metadata.tables[table_name].c[column_name].type
        assert isinstance(column_type, VECTOR)
        assert column_type.dim == VECTOR_DIMENSIONS == 1024


def test_models_compile_for_postgresql_compatible_dialect() -> None:
    ddl = str(
        CreateTable(Base.metadata.tables["document_chunks"]).compile(dialect=postgresql.dialect())
    )
    assert "VECTOR(1024)" in ddl
    assert "JSONB" in ddl


def test_idempotency_and_partial_unique_indexes_exist() -> None:
    tasks = Base.metadata.tables["tasks"]
    assert any(constraint.name == "uq_tasks_run_dedupe_key" for constraint in tasks.constraints)

    assignments = Base.metadata.tables["task_assignments"]
    active_index = next(
        index for index in assignments.indexes if index.name == "uq_task_assignments_one_active"
    )
    assert active_index.unique is True
    assert str(active_index.dialect_options["postgresql"]["where"]) == "active"


def test_evidence_relationships_are_foreign_keyed() -> None:
    citations = Base.metadata.tables["citations"]
    targets = {fk.target_fullname for fk in citations.foreign_keys}
    assert targets == {"claims.id", "document_chunks.id"}
