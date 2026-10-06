"""Add body, author, and tags to posts.

Revision ID: 0001_blog_post_fields
Revises:
"""

from typing import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision: str = "0001_blog_post_fields"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "posts" not in inspector.get_table_names():
        op.create_table(
            "posts",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("title", sa.String(length=200), nullable=False),
            sa.Column("body", sa.Text(), nullable=False),
            sa.Column("author", sa.String(length=150), nullable=False),
            sa.Column(
                "tags",
                sa.JSON().with_variant(postgresql.JSONB(), "postgresql"),
                server_default=sa.text("'[]'"),
                nullable=False,
            ),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_posts_id", "posts", ["id"], unique=False)
        return

    columns = {column["name"] for column in inspector.get_columns("posts")}
    if "body" not in columns and "content" in columns:
        op.alter_column("posts", "content", new_column_name="body")
        columns.remove("content")
        columns.add("body")
    if "author" not in columns:
        op.add_column(
            "posts",
            sa.Column(
                "author",
                sa.String(length=150),
                server_default="Unknown",
                nullable=False,
            ),
        )
    if "tags" not in columns:
        op.add_column(
            "posts",
            sa.Column(
                "tags",
                sa.JSON().with_variant(postgresql.JSONB(), "postgresql"),
                server_default=sa.text("'[]'"),
                nullable=False,
            ),
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "posts" not in inspector.get_table_names():
        return

    columns = {column["name"] for column in inspector.get_columns("posts")}
    if "tags" in columns:
        op.drop_column("posts", "tags")
    if "author" in columns:
        op.drop_column("posts", "author")
    if "body" in columns and "content" not in columns:
        op.alter_column("posts", "body", new_column_name="content")
