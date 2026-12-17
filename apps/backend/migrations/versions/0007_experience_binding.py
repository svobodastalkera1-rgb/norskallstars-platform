"""Preserve the accepted semantic documents on explicitly opted-in releases."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "0007_experience_binding"
down_revision = "0006_learning_engagement"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("course_releases", sa.Column("semantic_documents", JSONB(), nullable=True))


def downgrade() -> None:
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM course_releases WHERE semantic_documents IS NOT NULL
            ) THEN
                RAISE EXCEPTION 'Cannot remove accepted Experience release bindings';
            END IF;
        END $$;
        """
    )
    op.drop_column("course_releases", "semantic_documents")
