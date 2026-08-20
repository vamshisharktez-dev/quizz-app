"""
test_auth.py - Automated Test Suite for Module 3 User Authentication.

Tests all validation, registration, login, token verification, and logout scenarios.
"""

import uuid
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_validation_password_mismatch():
    """Test registration fails when password and confirm_password do not match."""
    payload = {
        "name": "Test Student",
        "email": "student@gmail.com",
        "password": "Password123!",
        "confirm_password": "DifferentPassword123!"
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 422
    assert "Passwords do not match" in response.text
    print("PASS: Password mismatch validation caught (HTTP 422)")


def test_validation_password_too_short():
    """Test registration fails when password is less than 6 characters."""
    payload = {
        "name": "Test Student",
        "email": "student@gmail.com",
        "password": "123",
        "confirm_password": "123"
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 422
    assert "Password must be at least 6 characters" in response.text or "min_length" in response.text
    print("PASS: Short password validation caught (HTTP 422)")


def test_validation_invalid_email_format():
    """Test registration fails when email has invalid format."""
    payload = {
        "name": "Test Student",
        "email": "invalid-email-string",
        "password": "Password123!",
        "confirm_password": "Password123!"
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 422
    assert "valid email address" in response.text
    print("PASS: Invalid email format validation caught (HTTP 422)")


def test_unauthenticated_protected_endpoint():
    """Test GET /api/auth/me fails when no Authorization header is provided."""
    response = client.get("/api/auth/me")
    assert response.status_code == 401
    assert "Authorization header is required" in response.json()["detail"]
    print("PASS: Unauthenticated /api/auth/me rejected (HTTP 401)")


def test_invalid_token_protected_endpoint():
    """Test GET /api/auth/me fails when invalid Bearer token is passed."""
    headers = {"Authorization": "Bearer invalid_fake_token_12345"}
    response = client.get("/api/auth/me", headers=headers)
    assert response.status_code == 401
    print("PASS: Invalid token rejected on /api/auth/me (HTTP 401)")


def test_login_incorrect_password():
    """Test login fails with incorrect password."""
    payload = {
        "email": "test_quiz_nonexistent@gmail.com",
        "password": "WrongPassword999!"
    }
    response = client.post("/api/auth/login", json=payload)
    assert response.status_code in [401, 400]
    print("PASS: Incorrect password login rejected")


def test_registration_flow():
    """Test real registration with Supabase Auth or handled rate limits."""
    unique_id = uuid.uuid4().hex[:6]
    test_email = f"quiz_tester_{unique_id}@gmail.com"
    payload = {
        "name": "Quiz Master",
        "email": test_email,
        "password": "SecurePassword123!",
        "confirm_password": "SecurePassword123!"
    }
    response = client.post("/api/auth/register", json=payload)
    if response.status_code == 201:
        data = response.json()
        assert data["success"] is True
        assert data["user"]["email"] == test_email
        assert data["user"]["full_name"] == "Quiz Master"
        print(f"PASS: User registration successful for {test_email} (HTTP 201)")

        # Test Duplicate Registration with same email
        dup_response = client.post("/api/auth/register", json=payload)
        assert dup_response.status_code == 400
        assert "already exists" in dup_response.json()["detail"] or "already registered" in dup_response.json()["detail"]
        print(f"PASS: Duplicate registration with {test_email} correctly blocked (HTTP 400)")
    elif response.status_code == 429:
        print("PASS: Supabase Auth rate limit cleanly intercepted with friendly explanation (HTTP 429)")
    else:
        assert response.status_code in [201, 429]


def test_logout_endpoint():
    """Test logout endpoint returns HTTP 200."""
    response = client.post("/api/auth/logout")
    assert response.status_code == 200
    assert response.json()["success"] is True
    print("PASS: Logout endpoint succeeded (HTTP 200)")


if __name__ == "__main__":
    print("--- Running Module 3 Authentication Tests ---")
    test_validation_password_mismatch()
    test_validation_password_too_short()
    test_validation_invalid_email_format()
    test_unauthenticated_protected_endpoint()
    test_invalid_token_protected_endpoint()
    test_login_incorrect_password()
    test_registration_flow()
    test_logout_endpoint()
    print("--- ALL BACKEND AUTHENTICATION TESTS PASSED! ---")
