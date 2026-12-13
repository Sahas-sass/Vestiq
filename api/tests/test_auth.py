from tests.conftest import register


def _login(client, username="owner@factory.lk", password="secret-pass-1"):
    return client.post("/api/v1/auth/login", data={"username": username, "password": password})


def test_register_returns_token_and_me_shows_tenant(client):
    token = register(client)
    res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert res.status_code == 200
    body = res.json()
    assert body["email"] == "owner@factory.lk"
    assert body["role"] == "owner"
    assert body["tenant"]["name"] == "Acme Garments"


def test_register_duplicate_email_rejected(client):
    register(client)
    res = client.post(
        "/api/v1/auth/register",
        json={
            "company_name": "Other",
            "full_name": "Someone",
            "email": "OWNER@factory.lk",
            "password": "another-pass",
        },
    )
    assert res.status_code == 409


def test_register_validates_input(client):
    res = client.post(
        "/api/v1/auth/register",
        json={"company_name": "X", "full_name": "Y", "email": "bad", "password": "short"},
    )
    assert res.status_code == 422


def test_login_is_case_insensitive_on_email(client):
    register(client)
    res = _login(client, username="Owner@Factory.lk")
    assert res.status_code == 200
    assert res.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    register(client)
    assert _login(client, password="wrong-password").status_code == 401


def test_login_unknown_user(client):
    assert _login(client, username="nobody@factory.lk").status_code == 401


def test_me_requires_valid_token(client):
    assert client.get("/api/v1/auth/me").status_code == 401
    res = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert res.status_code == 401
