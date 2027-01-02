from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from http.cookies import SimpleCookie

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base, get_db
from app.main import app
from app.routes.auth import ALGORITHM, SECRET_KEY, SESSION_COOKIE_NAME
from app.utils.security import create_jwt_token

TEST_EMAIL = "test@example.com"
TEST_PASSWORD = "password123"
SAME_ORIGIN = "http://localhost:8000"


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Use a fresh in-memory SQLite database so auth tests never touch shared data."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session_local = sessionmaker(autoflush=False, autocommit=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def register_test_user(client: TestClient) -> dict:
    response = client.post(
        "/auth/register",
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "first_name": "Test",
            "last_name": "User",
        },
    )
    assert response.status_code == 201
    return response.json()


def browser_login(client: TestClient, email: str = TEST_EMAIL, password: str = TEST_PASSWORD):
    return client.post(
        "/auth/session/login",
        json={"email": email, "password": password},
        headers={"Origin": SAME_ORIGIN},
    )


def browser_register(
    client: TestClient,
    email: str = TEST_EMAIL,
    password: str = TEST_PASSWORD,
    first_name: str = "Test",
    last_name: str = "User",
):
    return client.post(
        "/auth/session/register",
        json={
            "email": email,
            "password": password,
            "first_name": first_name,
            "last_name": last_name,
        },
        headers={"Origin": SAME_ORIGIN},
    )


def test_register_user_nine_character_password(client: TestClient):
    response = client.post(
        "/auth/register",
        json={
            "email": "nine@example.com",
            "password": "123456789",
            "first_name": "Nine",
            "last_name": "Character",
        },
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["msg"] == "String should have at least 10 characters"


def test_register_user_sixty_five_character_password(client: TestClient):
    response = client.post(
        "/auth/register",
        json={
            "email": "sixtyfive@example.com",
            "password": "12345678901234567890123456789012345678901234567890123456789012345",
            "first_name": "SixtyFive",
            "last_name": "Character",
        },
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["msg"] == "String should have at most 64 characters"


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("ten@example.com", "1234567890"),
        ("sixtyfour@example.com", "1234567890123456789012345678901234567890123456789012345678901234"),
        ("multibyte@example.com", "😀" * 20),  # 20 characters, 80 UTF-8 bytes
    ],
    ids=["ten-characters", "sixty-four-characters", "multi-byte-over-72-bytes"],
)
def test_register_user_accepts_password_within_limits(
    client: TestClient, email: str, password: str
):
    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
            "first_name": "Valid",
            "last_name": "Character",
        },
    )
    assert response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200


@pytest.mark.parametrize(
    ("path", "headers"),
    [
        ("/auth/register", {}),
        ("/auth/session/register", {"Origin": SAME_ORIGIN}),
    ],
    ids=["api", "browser"],
)
def test_register_unique_violation_race_returns_conflict(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
    path: str,
    headers: dict[str, str],
):
    def raise_unique_violation(self):
        raise IntegrityError(
            "INSERT INTO users",
            {},
            Exception("UNIQUE constraint failed: users.email"),
        )

    monkeypatch.setattr(Session, "commit", raise_unique_violation)

    response = client.post(
        path,
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "first_name": "Race",
            "last_name": "User",
        },
        headers=headers,
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Email already registered"}
    assert "set-cookie" not in response.headers


def test_browser_register_creates_account_and_signs_in_with_session_cookie(client: TestClient):
    response = browser_register(
        client, email="new@example.com", first_name="New", last_name="Golfer"
    )

    assert response.status_code == 201
    registered_user = response.json()
    assert registered_user["email"] == "new@example.com"
    assert "access_token" not in registered_user
    assert "token" not in registered_user

    parsed_cookie = SimpleCookie()
    parsed_cookie.load(response.headers["set-cookie"])
    assert len(parsed_cookie) == 1
    cookie = next(iter(parsed_cookie.values()))
    assert cookie.value
    assert cookie["httponly"]
    assert cookie["samesite"].lower() == "lax"
    assert cookie["path"] == "/"
    assert not cookie["max-age"]
    assert not cookie["expires"]

    session_response = client.get("/auth/session")
    assert session_response.status_code == 200
    assert session_response.json() == registered_user


@pytest.mark.parametrize(
    "headers",
    [{}, {"Origin": "https://attacker.example"}],
    ids=["missing-origin", "wrong-origin"],
)
def test_browser_register_rejects_cross_origin_without_creating_account(
    client: TestClient, headers: dict[str, str]
):
    response = client.post(
        "/auth/session/register",
        json={
            "email": TEST_EMAIL,
            "password": TEST_PASSWORD,
            "first_name": "Test",
            "last_name": "User",
        },
        headers=headers,
    )

    assert response.status_code == 403
    assert "set-cookie" not in response.headers
    assert client.get("/auth/session").status_code == 401
    assert client.post(
        "/auth/login",
        json={"email": TEST_EMAIL, "password": TEST_PASSWORD},
    ).status_code == 401


def test_browser_register_duplicate_email_returns_conflict_without_session(client: TestClient):
    register_test_user(client)

    response = browser_register(client)

    assert response.status_code == 409
    assert response.json() == {"detail": "Email already registered"}
    assert "set-cookie" not in response.headers


@pytest.mark.parametrize(
    ("payload", "invalid_field"),
    [
        (
            {
                "email": "not-an-email",
                "password": TEST_PASSWORD,
                "first_name": "Test",
                "last_name": "User",
            },
            "email",
        ),
        (
            {
                "email": "blank-first@example.com",
                "password": TEST_PASSWORD,
                "first_name": "   ",
                "last_name": "User",
            },
            "first_name",
        ),
        (
            {
                "email": "blank-last@example.com",
                "password": TEST_PASSWORD,
                "first_name": "Test",
                "last_name": "",
            },
            "last_name",
        ),
        (
            {
                "email": "missing-last@example.com",
                "password": TEST_PASSWORD,
                "first_name": "Test",
            },
            "last_name",
        ),
        (
            {
                "email": "short-password@example.com",
                "password": "123456789",
                "first_name": "Test",
                "last_name": "User",
            },
            "password",
        ),
        (
            {
                "email": "long-password@example.com",
                "password": "a" * 65,
                "first_name": "Test",
                "last_name": "User",
            },
            "password",
        ),
    ],
    ids=[
        "invalid-email",
        "blank-first-name",
        "blank-last-name",
        "missing-last-name",
        "short-password",
        "long-password",
    ],
)
def test_browser_register_rejects_invalid_input(
    client: TestClient, payload: dict, invalid_field: str
):
    response = client.post(
        "/auth/session/register",
        json=payload,
        headers={"Origin": SAME_ORIGIN},
    )

    assert response.status_code == 422
    assert any(
        error["loc"][-1] == invalid_field for error in response.json()["detail"]
    )
    assert "set-cookie" not in response.headers


def test_register_user_and_unknown_email(client: TestClient):
    register_test_user(client)

    response_unknown_email = client.post(
        "/auth/login",
        json={"email": "unknown@example.com", "password": TEST_PASSWORD},
    )

    assert response_unknown_email.status_code == 401
    assert response_unknown_email.json() == {"detail": "Invalid credentials"}


def test_registered_user_wrong_password(client: TestClient):
    register_test_user(client)

    response_wrong_password = client.post(
        "/auth/login",
        json={"email": TEST_EMAIL, "password": "wrongpassword"},
    )

    assert response_wrong_password.status_code == 401
    assert response_wrong_password.json() == {"detail": "Invalid credentials"}


@pytest.mark.parametrize(
    "password",
    ["123456789", "a" * 65, "😀" * 20],
    ids=["below-minimum", "above-maximum", "multibyte-over-72-bytes"],
)
def test_out_of_range_or_multibyte_password_rejected_like_wrong_password(
    client: TestClient, password: str
):
    register_test_user(client)

    api_response = client.post(
        "/auth/login",
        json={"email": TEST_EMAIL, "password": password},
    )
    browser_response = browser_login(client, password=password)

    assert api_response.status_code == 401
    assert api_response.json() == {"detail": "Invalid credentials"}
    assert browser_response.status_code == 401
    assert browser_response.json() == {"detail": "Invalid credentials"}


def test_bearer_login_still_returns_token_for_api_clients(client: TestClient):
    register_test_user(client)

    login_response = client.post(
        "/auth/login",
        json={"email": TEST_EMAIL, "password": TEST_PASSWORD},
    )

    assert login_response.status_code == 200
    assert login_response.json()["token_type"] == "bearer"
    access_token = login_response.json()["access_token"]
    assert access_token

    current_user_response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert current_user_response.status_code == 200
    assert current_user_response.json()["email"] == TEST_EMAIL

    profile = {
        "email": TEST_EMAIL,
        "first_name": "Updated",
        "last_name": "User",
    }
    update_response = client.post(
        "/auth/update",
        json=profile,
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert update_response.status_code == 200
    assert {key: update_response.json()[key] for key in profile} == profile


def test_browser_login_sets_session_cookie_without_returning_token(client: TestClient):
    register_test_user(client)

    response = browser_login(client)

    assert response.status_code == 200
    assert "access_token" not in response.json()
    assert "token" not in response.json()

    parsed_cookie = SimpleCookie()
    parsed_cookie.load(response.headers["set-cookie"])
    assert len(parsed_cookie) == 1
    cookie = next(iter(parsed_cookie.values()))
    assert cookie.value
    assert cookie["httponly"]
    assert cookie["samesite"].lower() == "lax"
    assert cookie["path"] == "/"
    assert not cookie["max-age"]
    assert not cookie["expires"]


def test_browser_session_returns_user_and_rejects_invalid_cookie(client: TestClient):
    registered_user = register_test_user(client)
    assert client.get("/auth/session").status_code == 401

    login_response = browser_login(client)
    assert login_response.status_code == 200

    session_response = client.get("/auth/session")

    assert session_response.status_code == 200
    assert session_response.json() == registered_user

    parsed_cookie = SimpleCookie()
    parsed_cookie.load(login_response.headers["set-cookie"])
    cookie_name = next(iter(parsed_cookie.keys()))
    client.cookies.clear()
    client.cookies.set(cookie_name, "not-a-valid-token")

    invalid_session_response = client.get("/auth/session")

    assert invalid_session_response.status_code == 401


def test_expired_browser_session_returns_unauthorized(client: TestClient):
    registered_user = register_test_user(client)
    expired_token = create_jwt_token(
        {
            "user_id": registered_user["id"],
            "exp": datetime.now(timezone.utc) - timedelta(seconds=1),
        },
        SECRET_KEY,
        ALGORITHM,
    )
    client.cookies.set(SESSION_COOKIE_NAME, expired_token)

    response = client.get("/auth/session")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid session"}


def test_browser_login_uses_same_error_for_unknown_email_and_wrong_password(client: TestClient):
    register_test_user(client)

    unknown_email_response = browser_login(client, email="unknown@example.com")
    wrong_password_response = browser_login(client, password="wrongpassword")

    assert unknown_email_response.status_code == 401
    assert unknown_email_response.json() == {"detail": "Invalid credentials"}
    assert wrong_password_response.status_code == 401
    assert wrong_password_response.json() == unknown_email_response.json()


def test_browser_login_rejects_cross_origin_request(client: TestClient):
    register_test_user(client)

    response = client.post(
        "/auth/session/login",
        json={"email": TEST_EMAIL, "password": TEST_PASSWORD},
        headers={"Origin": "https://attacker.example"},
    )

    assert response.status_code == 403
    assert "set-cookie" not in response.headers


def test_browser_profile_update_persists_with_session_cookie(client: TestClient):
    register_test_user(client)
    assert browser_login(client).status_code == 200
    profile = {
        "email": "changed@example.com",
        "first_name": "Changed",
        "last_name": "Name",
    }

    response = client.post(
        "/auth/session/update", json=profile, headers={"Origin": SAME_ORIGIN}
    )

    assert response.status_code == 200
    assert {key: response.json()[key] for key in profile} == profile
    session = client.get("/auth/session")
    assert {key: session.json()[key] for key in profile} == profile


def test_browser_profile_update_requires_session_and_same_origin(client: TestClient):
    register_test_user(client)
    profile = {
        "email": TEST_EMAIL,
        "first_name": "Changed",
        "last_name": "User",
    }
    assert client.post(
        "/auth/session/update", json=profile, headers={"Origin": SAME_ORIGIN}
    ).status_code == 401
    assert browser_login(client).status_code == 200

    for headers in ({}, {"Origin": "https://attacker.example"}):
        response = client.post("/auth/session/update", json=profile, headers=headers)
        assert response.status_code == 403
    assert client.get("/auth/session").json()["first_name"] == "Test"


def test_browser_logout_clears_session_and_rejects_cross_origin(client: TestClient):
    register_test_user(client)
    login_response = browser_login(client)
    assert login_response.status_code == 200

    cross_origin_logout = client.post(
        "/auth/session/logout",
        headers={"Origin": "https://attacker.example"},
    )
    assert cross_origin_logout.status_code == 403
    assert client.get("/auth/session").status_code == 200

    logout_response = client.post(
        "/auth/session/logout",
        headers={"Origin": SAME_ORIGIN},
    )

    assert logout_response.status_code == 204
    cleared_cookie = logout_response.headers["set-cookie"].lower()
    assert "max-age=0" in cleared_cookie or "expires=" in cleared_cookie
    assert client.get("/auth/session").status_code == 401
