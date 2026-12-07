"""Test setup for GrowPath AI.

The tests run against a separate, empty PostgreSQL database (never the real Neon one).
Set TEST_DATABASE_URL before running, for example:

    set TEST_DATABASE_URL=postgresql+psycopg://postgres@localhost:5432/growpath_test   (Windows)
    pytest -v
"""
import os
import uuid

import pytest

TEST_DB = os.getenv("TEST_DATABASE_URL")
if not TEST_DB:
    raise RuntimeError("Set TEST_DATABASE_URL to an empty test database before running pytest.")

# Must be set before the app is imported, so the app connects to the test database.
os.environ["DATABASE_URL"] = TEST_DB
os.environ.setdefault("SECRET_KEY", "test-only-secret-key-not-for-production")
os.environ["GEMINI_API_KEY"] = ""  # the AI tutor must use its fallback in tests

from sqlalchemy import text  # noqa: E402

from app.database import Base, engine, SessionLocal  # noqa: E402

# Start from an empty schema, then load the lesson content
with engine.begin() as conn:
    conn.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public;"))

from app import models  # noqa: E402
from app.seed import seed  # noqa: E402

seed()

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    return TestClient(app)


@pytest.fixture
def db():
    session = SessionLocal()
    yield session
    session.close()


def unique(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:6]}"


def register(client, role, parent_username=None, password="secret123"):
    username = unique(role)
    body = {"full_name": f"Test {role}", "username": username, "password": password, "role": role}
    if parent_username:
        body["parent_username"] = parent_username
    r = client.post("/api/auth/register", json=body)
    assert r.status_code == 201, r.text
    return username


def login(client, username, password="secret123"):
    r = client.post("/api/auth/login", json={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def family(client):
    """A fresh parent and linked student, with login headers for both."""
    parent = register(client, "parent")
    student = register(client, "student", parent_username=parent)
    return {
        "parent": parent,
        "student": student,
        "parent_h": login(client, parent),
        "student_h": login(client, student),
    }


def answers_for(db, topic_id, correct_count):
    """Build a quiz submission with exactly `correct_count` right answers."""
    questions = db.query(models.Question).filter_by(topic_id=topic_id).order_by(models.Question.id).all()
    out = []
    for i, q in enumerate(questions):
        right = next(o for o in q.options if o.is_correct)
        wrong = next(o for o in q.options if not o.is_correct)
        out.append({"question_id": q.id, "option_id": (right if i < correct_count else wrong).id})
    return {"answers": out}


def topic_ids(db):
    return [t.id for t in db.query(models.Topic).order_by(models.Topic.id).all()]
