"""add canvas generation version meta

Revision ID: 030
Revises: 029
Create Date: 2026-06-07 10:00:00.000000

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
        sa.Column("is_starred", sa.Boolean(), nullable=False, server_default="false"),
    )
    op.add_column(
        "canvas_item_generations",
        sa.Column("note", sa.Text(), nullable=True),
    )
    op.create_index(
        "ix_canvas_item_generations_is_starred",
        "canvas_item_generations",
        ["is_starred"],
    )


def downgrade():
    op.drop_index("ix_canvas_item_generations_is_starred", table_name="canvas_item_generations")
    op.drop_column("canvas_item_generations", "note")
    op.drop_column("canvas_item_generations", "is_starred")
