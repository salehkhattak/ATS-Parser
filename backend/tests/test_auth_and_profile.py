from fastapi.testclient import TestClient


def test_healthcheck(client: TestClient) -> None:
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "healthy"
    assert body["active_ai_provider"] == "heuristic"


def test_register_login_me_and_profile_flow(client: TestClient) -> None:
    reg_resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "Alex.Mercer@Example.com",
            "password": "SecurePassword2026",
            "full_name": "Alex Mercer",
        },
    )
    assert reg_resp.status_code == 201
    reg_data = reg_resp.json()
    assert reg_data["access_token"]
    assert reg_data["user"]["email"] == "alex.mercer@example.com"

    # Duplicate email returns 409
    dup_resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "alex.mercer@example.com",
            "password": "SecurePassword2026",
            "full_name": "Alex Duplicate",
        },
    )
    assert dup_resp.status_code == 409

    # Weak password rejected
    weak_resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": "weak@example.com",
            "password": "alllettersnopassworddigits",
            "full_name": "Weak User",
        },
    )
    assert weak_resp.status_code == 422

    # Invalid login rejected
    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "alex.mercer@example.com", "password": "WrongPassword99"},
    )
    assert bad_login.status_code == 401

    # Valid login succeeds
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "alex.mercer@example.com", "password": "SecurePassword2026"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Authenticated /me
    me_resp = client.get("/api/v1/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["full_name"] == "Alex Mercer"

    # Update profile preferences
    patch_resp = client.patch(
        "/api/v1/profile",
        headers=headers,
        json={
            "headline": "Senior Backend & Distributed Systems Engineer",
            "location": "San Francisco, CA",
            "target_roles": ["Senior Backend Engineer", "Platform Engineer"],
            "target_locations": ["San Francisco", "Remote"],
            "preferred_workplace": "remote",
            "years_of_experience": 6.0,
            "salary_expectation_min": 185000,
        },
    )
    assert patch_resp.status_code == 200
    updated_profile = patch_resp.json()["profile"]
    assert updated_profile["headline"] == "Senior Backend & Distributed Systems Engineer"
    assert updated_profile["preferred_workplace"] == "remote"
    assert "Platform Engineer" in updated_profile["target_roles"]


def test_protected_endpoints_reject_missing_or_invalid_jwt(client: TestClient) -> None:
    assert client.get("/api/v1/resumes").status_code == 401
    assert (
        client.get("/api/v1/resumes", headers={"Authorization": "Bearer tampered.jwt.token"}).status_code
        == 401
    )
