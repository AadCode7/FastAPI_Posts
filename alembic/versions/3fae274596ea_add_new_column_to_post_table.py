"""Add new column to post table

Revision ID: 3fae274596ea
Revises: ddaa8cf5c4d6
Create Date: 2025-10-29 18:26:04.980374

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3fae274596ea'
down_revision: Union[str, Sequence[str], None] = 'ddaa8cf5c4d6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('posts', sa.Column('owner_id', sa.Integer, nullable=False))
    pass


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('posts', 'owner_id')
    pass
