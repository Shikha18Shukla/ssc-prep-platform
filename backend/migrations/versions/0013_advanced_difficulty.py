"""Add ADVANCED to the question difficulty enum.

Revision ID: 0013_advanced_difficulty
Revises: 0012_auth_replacement
"""

from typing import Sequence, Union

from alembic import op


revision: str = "0013_advanced_difficulty"
down_revision: Union[str, None] = "0012_auth_replacement"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # PostgreSQL cannot use a newly added enum value in the same transaction
    # that adds it. Alembic's autocommit block runs this outside the migration
    # transaction; IF NOT EXISTS keeps it safe where ADVANCED already exists.
    # The addition is not transactional, so it survives a later failure by
    # design (PostgreSQL has no transactional enum-value removal).
    with op.get_context().autocommit_block():
        op.execute(
            "ALTER TYPE public.difficulty_level "
            "ADD VALUE IF NOT EXISTS 'ADVANCED'"
        )


def downgrade() -> None:
    # PostgreSQL cannot remove an enum value without recreating the type and
    # rewriting every dependent column. The additive value is intentionally
    # kept; no existing value is renamed, removed, or remapped.
    pass
