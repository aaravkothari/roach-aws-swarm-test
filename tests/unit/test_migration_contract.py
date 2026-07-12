from importlib import import_module


def test_initial_migration_defines_cosine_vector_indexes() -> None:
    migration = import_module("migrations.versions.0001_initial_schema")
    chunk_sql = " ".join(migration.DOCUMENT_CHUNKS_VECTOR_INDEX_SQL.split())
    finding_sql = " ".join(migration.FINDINGS_VECTOR_INDEX_SQL.split())

    assert chunk_sql == (
        "CREATE VECTOR INDEX document_chunks_embedding_idx "
        "ON document_chunks (workspace_id, embedding vector_cosine_ops)"
    )
    assert finding_sql == (
        "CREATE VECTOR INDEX findings_embedding_idx "
        "ON findings (workspace_id, embedding vector_cosine_ops)"
    )
