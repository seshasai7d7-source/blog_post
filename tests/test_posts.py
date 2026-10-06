from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import create_app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )
    Base.metadata.create_all(bind=test_engine)
    application = create_app(initialize_database=False)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    application.dependency_overrides[get_db] = override_get_db
    with TestClient(application) as test_client:
        yield test_client
    application.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_create_list_get_update_and_delete_post(client: TestClient) -> None:
    response = client.post(
        "/posts/",
        json={
            "title": "First post",
            "body": "Hello, blog",
            "author": "Alex",
            "tags": ["fastapi", "python"],
        },
    )
    assert response.status_code == 201
    created = response.json()
    assert created["title"] == "First post"
    assert created["body"] == "Hello, blog"
    assert created["author"] == "Alex"
    assert created["tags"] == ["fastapi", "python"]
    assert created["id"] == 1
    assert "created_at" in created
    assert "updated_at" in created

    assert client.get("/posts/").json() == [created]
    assert client.get("/posts/1").json() == created

    update_response = client.patch(
        "/posts/1",
        json={
            "title": "Updated post",
            "body": "Updated content",
            "author": "Sam",
            "tags": ["updated"],
        },
    )
    assert update_response.status_code == 200
    assert update_response.json()["title"] == "Updated post"
    assert update_response.json()["body"] == "Updated content"
    assert update_response.json()["author"] == "Sam"
    assert update_response.json()["tags"] == ["updated"]

    delete_response = client.delete("/posts/1")
    assert delete_response.status_code == 204
    assert client.get("/posts/1").status_code == 404


def test_missing_post_returns_404(client: TestClient) -> None:
    assert client.get("/posts/999").status_code == 404
    assert client.patch("/posts/999", json={"title": "Updated"}).status_code == 404
    assert client.delete("/posts/999").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"body": "Missing title", "author": "Alex"},
        {"title": "", "body": "Empty title", "author": "Alex"},
        {"title": "x" * 201, "body": "Title too long", "author": "Alex"},
        {"title": "Null title", "body": None, "author": "Alex"},
        {"title": "Blank tag", "body": "Post", "author": "Alex", "tags": [" "]},
    ],
)
def test_invalid_post_payload_returns_422(
    client: TestClient,
    payload: dict[str, object],
) -> None:
    assert client.post("/posts/", json=payload).status_code == 422


@pytest.mark.parametrize("payload", [{}, {"title": None}, {"body": None}, {"tags": None}])
def test_invalid_update_payload_returns_422(
    client: TestClient,
    payload: dict[str, object],
) -> None:
    assert client.patch("/posts/1", json=payload).status_code == 422


def test_list_posts_supports_pagination(client: TestClient) -> None:
    for index in range(3):
        response = client.post(
            "/posts/",
            json={
                "title": f"Post {index}",
                "body": f"Content {index}",
                "author": "Alex",
            },
        )
        assert response.status_code == 201

    page = client.get("/posts/", params={"skip": 1, "limit": 1})
    assert page.status_code == 200
    assert [post["title"] for post in page.json()] == ["Post 1"]


def test_list_posts_rejects_out_of_range_pagination(client: TestClient) -> None:
    assert client.get("/posts/", params={"skip": -1}).status_code == 422
    assert client.get("/posts/", params={"limit": 101}).status_code == 422


def test_list_posts_filters_and_sorts(client: TestClient) -> None:
    posts = [
        {
            "title": "First",
            "body": "First body",
            "author": "Alex",
            "tags": ["python", "api"],
        },
        {
            "title": "Second",
            "body": "Second body",
            "author": "Sam",
            "tags": ["python"],
        },
        {
            "title": "Third",
            "body": "Third body",
            "author": "Alex",
            "tags": ["database"],
        },
    ]
    created = []
    for post in posts:
        response = client.post("/posts/", json=post)
        assert response.status_code == 201
        created.append(response.json())

    newest = client.get("/posts/", params={"sort": "newest"}).json()
    oldest = client.get("/posts/", params={"sort": "oldest"}).json()
    assert [post["id"] for post in newest] == [post["id"] for post in reversed(oldest)]

    by_tag = client.get("/posts/", params={"tag": "python"}).json()
    assert {post["title"] for post in by_tag} == {"First", "Second"}

    by_author = client.get("/posts/", params={"author": "Alex"}).json()
    assert {post["title"] for post in by_author} == {"First", "Third"}

    filtered_page = client.get(
        "/posts/",
        params={
            "tag": "python",
            "author": "Alex",
            "created_after": created[0]["created_at"],
            "created_before": created[0]["created_at"],
            "sort": "oldest",
            "skip": 0,
            "limit": 1,
        },
    )
    assert filtered_page.status_code == 200
    assert [post["title"] for post in filtered_page.json()] == ["First"]


def test_list_posts_rejects_invalid_sort_and_date_range(client: TestClient) -> None:
    assert client.get("/posts/", params={"sort": "random"}).status_code == 422
    assert client.get(
        "/posts/",
        params={
            "created_after": "2025-01-02T00:00:00",
            "created_before": "2025-01-01T00:00:00",
        },
    ).status_code == 422
