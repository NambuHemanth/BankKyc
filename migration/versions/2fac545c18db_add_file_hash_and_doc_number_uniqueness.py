"""Add file_hash and doc_number uniqueness

Revision ID: 2fac545c18db
Revises: 414b9105702a
Create Date: 2025-12-22 23:31:24.693878

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '2fac545c18db'
down_revision: Union[str, Sequence[str], None] = '414b9105702a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Add doc_number column
    op.add_column(
        "documents",
        sa.Column("doc_number", sa.String(length=64), nullable=True)
    )

    # Add unique constraints
    op.create_unique_constraint("uq_documents_file_hash", "documents", ["file_hash"])
    op.create_unique_constraint("uq_documents_doc_number", "documents", ["doc_number"])


def downgrade() -> None:
    """Downgrade schema."""
    # Drop constraints and column
    op.drop_constraint("uq_documents_file_hash", "documents", type_="unique")
    op.drop_constraint("uq_documents_doc_number", "documents", type_="unique")
    op.drop_column("documents", "doc_number")

