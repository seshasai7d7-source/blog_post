from datetime import UTC, datetime
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import PostCreate, PostOut, PostUpdate


router = APIRouter(prefix="/posts", tags=["posts"])
DatabaseSession = Annotated[Session, Depends(get_db)]


@router.post("/", response_model=PostOut, status_code=status.HTTP_201_CREATED)
def create_post(post_data: PostCreate, db: DatabaseSession) -> PostOut:
    return crud.create_post(db, post_data)


@router.get("/", response_model=list[PostOut])
def list_posts(
    db: DatabaseSession,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    tag: str | None = None,
    author: str | None = None,
    created_after: datetime | None = None,
    created_before: datetime | None = None,
    sort: Literal["newest", "oldest"] = "newest",
) -> list[PostOut]:
    if (
        created_after is not None
        and created_before is not None
        and (
            created_after.replace(tzinfo=UTC)
            if created_after.tzinfo is None
            else created_after.astimezone(UTC)
        )
        > (
            created_before.replace(tzinfo=UTC)
            if created_before.tzinfo is None
            else created_before.astimezone(UTC)
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="created_after must be earlier than or equal to created_before",
        )
    return crud.list_posts(
        db,
        skip=skip,
        limit=limit,
        tag=tag,
        author=author,
        created_after=created_after,
        created_before=created_before,
        sort=sort,
    )


@router.get("/{post_id}", response_model=PostOut)
def get_post(post_id: int, db: DatabaseSession) -> PostOut:
    post = crud.get_post(db, post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return post


@router.patch("/{post_id}", response_model=PostOut)
def update_post(post_id: int, post_data: PostUpdate, db: DatabaseSession) -> PostOut:
    post = crud.get_post(db, post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return crud.update_post(db, post, post_data)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: DatabaseSession) -> Response:
    post = crud.get_post(db, post_id)
    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    crud.delete_post(db, post)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
