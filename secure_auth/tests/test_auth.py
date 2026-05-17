import pytest
from app import create_app
from app.extensions import db as _db
from config.settings import TestingConfig


@pytest.fixture(scope="session")
def app():
    _app = create_app(TestingConfig)
    with _app.app_context():
        _db.create_all()
        yield _app
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture(autouse=True)
def clean_db(app):
    yield
    with app.app_context():
        for table in reversed(_db.metadata.sorted_tables):
            _db.session.execute(table.delete())
        _db.session.commit()


# ── Registration ──────────────────────────────────────────────────────────────

def test_register_success(client):
    res = client.post("/api/auth/register", json={
        "username": "alice",
        "email": "alice@example.com",
        "password": "Secure123",
    })
    assert res.status_code == 201
    assert res.json["user"]["username"] == "alice"


def test_register_duplicate_email(client):
    payload = {"username": "alice", "email": "alice@example.com", "password": "Secure123"}
    client.post("/api/auth/register", json=payload)
    payload["username"] = "alice2"
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 409


def test_register_weak_password(client):
    res = client.post("/api/auth/register", json={
        "username": "bob",
        "email": "bob@example.com",
        "password": "short",
    })
    assert res.status_code == 422


# ── Login ─────────────────────────────────────────────────────────────────────

def test_login_success(client):
    client.post("/api/auth/register", json={
        "username": "carol",
        "email": "carol@example.com",
        "password": "Secure123",
    })
    res = client.post("/api/auth/login", json={
        "email": "carol@example.com",
        "password": "Secure123",
    })
    assert res.status_code == 200
    assert "access_token" in res.json
    assert "refresh_token" in res.json


def test_login_wrong_password(client):
    client.post("/api/auth/register", json={
        "username": "dave",
        "email": "dave@example.com",
        "password": "Secure123",
    })
    res = client.post("/api/auth/login", json={
        "email": "dave@example.com",
        "password": "WrongPass1",
    })
    assert res.status_code == 401


# ── Protected Route ───────────────────────────────────────────────────────────

def test_me_requires_auth(client):
    res = client.get("/api/auth/me")
    assert res.status_code == 401


def test_me_with_valid_token(client):
    client.post("/api/auth/register", json={
        "username": "eve",
        "email": "eve@example.com",
        "password": "Secure123",
    })
    login = client.post("/api/auth/login", json={
        "email": "eve@example.com",
        "password": "Secure123",
    })
    token = login.json["access_token"]
    res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.json["user"]["username"] == "eve"


# ── Token Refresh ─────────────────────────────────────────────────────────────

def test_token_refresh(client):
    client.post("/api/auth/register", json={
        "username": "frank",
        "email": "frank@example.com",
        "password": "Secure123",
    })
    login = client.post("/api/auth/login", json={
        "email": "frank@example.com",
        "password": "Secure123",
    })
    refresh_token = login.json["refresh_token"]
    res = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    assert res.status_code == 200
    assert "access_token" in res.json
    # Old refresh token must be revoked — reusing it should fail
    res2 = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    assert res2.status_code == 401
