import os

import pytest
from fastapi.testclient import TestClient

from app.db.database import SessionLocal
from app.main import app
from app.models.users import Users

TEST_EMAIL = "test@example.com"

def delete_test_user() -> None:
    with SessionLocal() as db:
        db.query(Users).filter(Users.email == TEST_EMAIL).delete(
            synchronize_session=False
        )
        db.commit()

@pytest.fixture
def client():
    if os.getenv("DB_TARGET", "").upper() != "DEV" and os.getenv("DB_TARGET", "").upper() != "LOCAL":
        pytest.fail("Auth tests require DB_TARGET=DEV or LOCAL; do not run them against PROD.")

    delete_test_user()

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        delete_test_user()

# Add a test that registers a user, then checks the response for an unknown email.
def test_register_user_and_unknown_email(client: TestClient):
    # Register a new user
    response = client.post("/auth/register", json={
        "email": TEST_EMAIL,
        "password": "password123",
        "first_name": "Test",
        "last_name": "User"
    })
    assert response.status_code == 201

    # Attempt to login with an unknown email
    response_unknown_email = client.post("/auth/login", json={
        "email": "unknown@example.com",
        "password": "password123"
    })
    assert response_unknown_email.status_code == 401
    assert response_unknown_email.json() == {"detail": "Invalid credentials"}

# Add a test for that same user with a wrong password.
def test_registered_user_wrong_password(client: TestClient):
    # Register a new user
    response = client.post("/auth/register", json={
        "email": TEST_EMAIL,
        "password": "password123",
        "first_name": "Test",
        "last_name": "User"
    })
    assert response.status_code == 201

    # Attempt to login with the correct email but wrong password
    response_wrong_password = client.post("/auth/login", json={
        "email": TEST_EMAIL,
        "password": "wrongpassword"
    })
    assert response_wrong_password.status_code == 401
    assert response_wrong_password.json() == {"detail": "Invalid credentials"}
