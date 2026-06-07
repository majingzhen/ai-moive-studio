"""add keyframe_status and keyframe_error_message to movie_shots

Revision ID: 031
Revises: 030
Create Date: 2026-06-08 12:00:00.000000

"""

import sqlalchemy as sa
from alembic import op


# revision identifiers, used by Alembic.
revision = "031"
down_revision = "030"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "movie_shots",
        sa.Column(
            "keyframe_status",
            sa.String(20),
            nullable=False,
            server_default="pending",
            comment="关键帧生成状态: pending/generating/completed/failed",
        ),
    )
    op.create_index("ix_movie_shots_keyframe_status", "movie_shots", ["keyframe_status"])

    op.add_column(
        "movie_shots",
        sa.Column(
            "keyframe_error_message",
            sa.Text(),
            nullable=True,
            comment="关键帧生成失败错误信息",
        ),
    )

    # 数据回填：已有 keyframe_url 的记录标记为 completed
    op.execute(
        "UPDATE movie_shots SET keyframe_status = 'completed' WHERE keyframe_url IS NOT NULL"
    )


def downgrade() -> None:
    op.drop_index("ix_movie_shots_keyframe_status", table_name="movie_shots")
    op.drop_column("movie_shots", "keyframe_error_message")
    op.drop_column("movie_shots", "keyframe_status")
