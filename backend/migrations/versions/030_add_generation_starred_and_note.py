"""add starred and note to canvas_item_generations

Revision ID: 030
Revises: 029
Create Date: 2026-06-07 12:00:00.000000

"""

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "030"
down_revision = "029"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "canvas_item_generations",
        sa.Column("starred", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column(
        "canvas_item_generations",
        sa.Column("note", sa.Text(), nullable=True),
    )


def downgrade():
    op.drop_column("canvas_item_generations", "note")
    op.drop_column("canvas_item_generations", "starred")
