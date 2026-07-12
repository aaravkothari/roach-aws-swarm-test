"""Create the durable research-swarm schema.

Revision ID: 0001_initial_schema
Revises: None
"""

from collections.abc import Sequence

from alembic import op

from swarm_brief.db import models  # noqa: F401 - materializes the baseline metadata
from swarm_brief.db.base import Base

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

DOCUMENT_CHUNKS_VECTOR_INDEX_SQL = """
CREATE VECTOR INDEX document_chunks_embedding_idx
ON document_chunks (workspace_id, embedding vector_cosine_ops)
"""

FINDINGS_VECTOR_INDEX_SQL = """
CREATE VECTOR INDEX findings_embedding_idx
ON findings (workspace_id, embedding vector_cosine_ops)
"""


def upgrade() -> None:
    """Create a baseline snapshot, followed by CockroachDB-specific ANN indexes."""
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind, checkfirst=False)
    op.execute(DOCUMENT_CHUNKS_VECTOR_INDEX_SQL)
    op.execute(FINDINGS_VECTOR_INDEX_SQL)


def downgrade() -> None:
    bind = op.get_bind()
    op.execute("DROP INDEX IF EXISTS findings_embedding_idx")
    op.execute("DROP INDEX IF EXISTS document_chunks_embedding_idx")
    Base.metadata.drop_all(bind=bind, checkfirst=True)
