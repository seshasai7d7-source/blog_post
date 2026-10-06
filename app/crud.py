from datetime import datetime
from typing import Literal

from sqlalchemy import cast, exists, func, select
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Session

from app.models import Post
from app.schemas import PostCreate, PostUpdate


def create_post(db: Session, post_data: PostCreate) -> Post:
    post = Post(**post_data.model_dump())
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def get_post(db: Session, post_id: int) -> Post | None:
    return db.get(Post, post_id)


def list_posts(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    tag: str | None = None,
    author: str | None = None,
    created_after: datetime | None = None,
    created_before: datetime | None = None,
    sort: Literal["newest", "oldest"] = "newest",
) -> list[Post]:
    statement = select(Post)
    if tag is not None:
        if db.bind is not None and db.bind.dialect.name == "postgresql":
            statement = statement.where(Post.tags.op("@>")(cast([tag], JSONB)))
        else:
            post_tags = func.json_each(Post.tags).table_valued("value").alias("post_tags")
            statement = statement.where(
                exists(
                    select(1)
                    .select_from(post_tags)
                    .where(post_tags.c.value == tag)
                )
            )
    if author is not None:
        statement = statement.where(Post.author == author)
    if created_after is not None:
        statement = statement.where(Post.created_at >= created_after)
    if created_before is not None:
        statement = statement.where(Post.created_at <= created_before)
    if sort == "oldest":
        statement = statement.order_by(Post.created_at.asc(), Post.id.asc())
    else:
        statement = statement.order_by(Post.created_at.desc(), Post.id.desc())
    statement = statement.offset(skip).limit(limit)
    return list(db.scalars(statement).all())


def update_post(db: Session, post: Post, post_data: PostUpdate) -> Post:
    for field, value in post_data.model_dump(exclude_unset=True).items():
        setattr(post, field, value)
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post: Post) -> None:
    db.delete(post)
    db.commit()
