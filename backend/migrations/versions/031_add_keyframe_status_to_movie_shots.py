"""add keyframe status to movie shots

Revision ID: 031
Revises: 030
Create Date: 2026-06-08 10:00:00.000000

"""

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "031"
down_revision = "030"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "movie_shots",
        sa.Column("keyframe_status", sa.String(20), nullable=False, server_default="pending"),
    )
    op.add_column(
        "movie_shots",
        sa.Column("keyframe_error_message", sa.Text(), nullable=True),
    )
    op.create_index(
        "ix_movie_shots_keyframe_status",
        "movie_shots",
        ["keyframe_status"],
    )


def downgrade():
    op.drop_index("ix_movie_shots_keyframe_status", table_name="movie_shots")
    op.drop_column("movie_shots", "keyframe_error_message")
    op.drop_column("movie_shots", "keyframe_status")
