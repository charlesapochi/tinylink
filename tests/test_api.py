import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db
from models import URL
from dotenv import load_dotenv

load_dotenv()

TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL is not set")

test_engine = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.create_all(bind=test_engine)

    with TestingSessionLocal() as db:
        db.query(URL).delete()
        db.commit()

    yield


client = TestClient(app, follow_redirects=False)


def test_health_check():
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_shorten_url():
    response = client.post(
        "/shorten",
        json={"url": "https://www.google.com"},
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["code"]) == 6
    assert data["original_url"] == "https://www.google.com/"


def test_redirect_url():
    shorten_response = client.post(
        "/shorten",
        json={"url": "https://www.google.com"},
    )

    code = shorten_response.json()["code"]

    response = client.get(f"/{code}")

    assert response.status_code == 307
    assert response.headers["location"] == "https://www.google.com/"


def test_unknown_code():
    response = client.get("/notreal")

    assert response.status_code == 404


def test_invalid_url():
    response = client.post(
        "/shorten",
        json={"url": "not-a-valid-url"},
    )

    assert response.status_code == 422