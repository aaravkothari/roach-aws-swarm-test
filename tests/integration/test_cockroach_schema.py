import os
import uuid

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text

pytestmark = pytest.mark.integration


@pytest.fixture(scope="module")
def migrated_engine():
    database_url = os.getenv("TEST_DATABASE_URL")
    if not database_url:
        pytest.skip("Set TEST_DATABASE_URL to a disposable CockroachDB database")

    config = Config("alembic.ini")
    config.set_main_option("sqlalchemy.url", database_url)
    os.environ["COCKROACH_DATABASE_URL"] = database_url
    command.upgrade(config, "head")
    engine = create_engine(database_url)
    try:
        yield engine
    finally:
        engine.dispose()


def test_vector_insert_and_cosine_distance(migrated_engine) -> None:
    workspace_id = uuid.uuid4()
    document_id = uuid.uuid4()
    vector = "[1," + ",".join(["0"] * 1023) + "]"

    with migrated_engine.begin() as connection:
        connection.execute(
            text("INSERT INTO workspaces (id, slug) VALUES (:id, :slug)"),
            {"id": workspace_id, "slug": f"schema-test-{workspace_id}"},
        )
        connection.execute(
            text(
                """
                INSERT INTO documents
                    (id, workspace_id, filename, media_type, s3_key, sha256, byte_size, status)
                VALUES
                    (:id, :workspace_id, 'test.txt', 'text/plain', :s3_key, :sha256, 4, 'ready')
                """
            ),
            {
                "id": document_id,
                "workspace_id": workspace_id,
                "s3_key": f"tests/{document_id}",
                "sha256": uuid.uuid4().hex + uuid.uuid4().hex,
            },
        )
        distance = connection.execute(
            text(
                """
                INSERT INTO document_chunks
                    (workspace_id, document_id, ordinal, char_start, char_end, content,
                     content_hash, embedding)
                VALUES
                    (:workspace_id, :document_id, 0, 0, 4, 'test', :content_hash,
                     CAST(:embedding AS VECTOR))
                RETURNING embedding <=> CAST(:embedding AS VECTOR)
                """
            ),
            {
                "workspace_id": workspace_id,
                "document_id": document_id,
                "content_hash": uuid.uuid4().hex + uuid.uuid4().hex,
                "embedding": vector,
            },
        ).scalar_one()

    assert distance == pytest.approx(0.0)
