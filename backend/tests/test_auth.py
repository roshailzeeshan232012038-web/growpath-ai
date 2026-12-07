"""Registration, login and role checks (FR-02 to FR-06, NFR-01, NFR-03)."""
from conftest import login, register, unique


def test_parent_and_student_register_and_link(client, family):
    me = client.get("/api/auth/me", headers=family["student_h"])
    assert me.status_code == 200
    assert me.json()["role"] == "student"


def test_register_empty_name_is_refused(client):
    r = client.post("/api/auth/register", json={
        "full_name": "", "username": unique("x"), "password": "secret123", "role": "parent"})
    assert r.status_code == 400
    assert r.json()["detail"] == "Please enter your full name."


def test_student_with_unknown_parent_is_refused(client):
    r = client.post("/api/auth/register", json={
        "full_name": "Ahmed Ali", "username": unique("ahmed"), "password": "secret123",
        "role": "student", "parent_username": "nobody_here"})
    assert r.status_code == 400
    assert "No parent account found" in r.json()["detail"]


def test_duplicate_username_is_refused(client):
    name = register(client, "parent")
    r = client.post("/api/auth/register", json={
        "full_name": "Copy", "username": name, "password": "secret123", "role": "parent"})
    assert r.status_code == 400
    assert "already taken" in r.json()["detail"]


def test_password_over_72_bytes_is_refused(client):
    r = client.post("/api/auth/register", json={
        "full_name": "Long", "username": unique("long"), "password": "a" * 73, "role": "parent"})
    assert r.status_code == 400


def test_wrong_password_gives_generic_message(client):
    name = register(client, "parent")
    r = client.post("/api/auth/login", json={"username": name, "password": "wrong123"})
    assert r.status_code == 401
    assert r.json()["detail"] == "Wrong username or password."


def test_password_is_stored_as_bcrypt_hash(client, db):
    from app import models
    name = register(client, "parent")
    user = db.query(models.User).filter_by(username=name).one()
    assert user.password_hash != "secret123"
    assert user.password_hash.startswith("$2")


def test_no_token_gives_401(client):
    assert client.get("/api/progress/me").status_code == 401


def test_parent_cannot_open_student_endpoint(client, family):
    assert client.get("/api/progress/me", headers=family["parent_h"]).status_code == 403


def test_student_cannot_open_parent_endpoint(client, family):
    assert client.get("/api/parent/children", headers=family["student_h"]).status_code == 403


def test_parent_sees_only_own_children(client, family):
    other = register(client, "parent")
    register(client, "student", parent_username=other)
    kids = client.get("/api/parent/children", headers=family["parent_h"]).json()
    assert len(kids) == 1
