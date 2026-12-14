"""Test fixtures: isolated SQLite DB and an authenticated client."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(autouse=True)
def _reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def _override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _override_get_db


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def user(client):
    resp = client.post(
        "/auth/register",
        json={"email": "alice@example.com", "password": "password123"},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


@pytest.fixture
def auth_headers(client, user):
    resp = client.post(
        "/auth/login",
        data={"username": "alice@example.com", "password": "password123"},
    )
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def category(client, auth_headers):
    resp = client.post("/categories", json={"name": "Groceries"}, headers=auth_headers)
    assert resp.status_code == 201, resp.text
    return resp.json()


def make_transaction(client, auth_headers, **overrides):
    payload = {
        "amount": "50.00",
        "kind": "expense",
        "date": "2026-01-15",
        "description": "Weekly shop",
    }
    payload.update(overrides)
    resp = client.post("/transactions", json=payload, headers=auth_headers)
    assert resp.status_code == 201, resp.text
    return resp.json()
