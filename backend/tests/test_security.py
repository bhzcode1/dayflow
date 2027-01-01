import re
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.database import SessionLocal
from app.main import app, hash_plain_text_passwords
from app.models.user import User

from .conftest import PASSWORD

PUBLIC = {("GET", "/"), ("GET", "/health"), ("POST", "/auth/login"), ("POST", "/auth/register")}
LEAVE = {"leave_type": "Sick", "start_date": "2030-01-01", "end_date": "2030-01-02"}
PAY = {"basic_salary": 100, "net_salary": 100, "month": "2030-01"}


def all_routes():
    return sorted(
        (method.upper(), path)
        for path, operations in app.openapi()["paths"].items()
        for method in operations
    )


def test_every_route_except_sign_in_requires_a_token(client):
    routes = all_routes()
    assert len(routes) > 20
    for method, path in routes:
        if (method, path) in PUBLIC:
            continue
        response = client.request(method, re.sub(r"{\w+}", "1", path))
        assert response.status_code == 401, f"{method} {path} returned {response.status_code}"


def test_password_is_hashed_and_never_returned(client, sign_up):
    user_id, headers = sign_up("asha")
    with SessionLocal() as db:
        stored = db.get(User, user_id).password
    assert stored.startswith("$argon2") and PASSWORD not in stored
    assert "password" not in client.get("/auth/me", headers=headers).json()


def test_wrong_password_and_unknown_email_look_the_same(client, sign_up):
    sign_up("asha")
    wrong = client.post("/auth/login", json={"email": "asha@example.com", "password": "Wrong-Pass-1"})
    unknown = client.post("/auth/login", json={"email": "nobody@example.com", "password": PASSWORD})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_old_user_id_header_no_longer_works(client, sign_up):
    hr_id, _ = sign_up("hana", "HR")
    assert client.get("/payroll/all", headers={"X-User-ID": str(hr_id)}).status_code == 401


def test_forged_unsigned_and_expired_tokens_are_rejected(client, sign_up):
    hr_id, _ = sign_up("hana", "HR")
    now = datetime.now(timezone.utc)
    good = {"sub": str(hr_id), "exp": now + timedelta(hours=1)}
    tokens = [
        jwt.encode(good, "attacker-secret-that-is-long-enough-123", algorithm="HS256"),
        jwt.encode(good, None, algorithm="none"),
        jwt.encode({**good, "exp": now - timedelta(minutes=1)}, "test-secret-that-is-long-enough-for-hs256", algorithm="HS256"),
        jwt.encode({"sub": str(hr_id)}, "test-secret-that-is-long-enough-for-hs256", algorithm="HS256"),
        "demo-token",
    ]
    for token in tokens:
        assert client.get("/payroll/all", headers={"Authorization": f"Bearer {token}"}).status_code == 401


@pytest.mark.parametrize("role", ["HR", "hr", "Hr"])
def test_hr_sign_up_needs_the_invite_code(client, role):
    body = {"name": "Eve", "email": "eve@example.com", "password": PASSWORD, "role": role, "employee_id": "E-9"}
    assert client.post("/auth/register", json=body).status_code == 403
    assert client.post("/auth/register", json={**body, "invite_code": "guess"}).status_code == 403


def test_hr_sign_up_is_closed_when_no_code_is_configured(client, monkeypatch):
    monkeypatch.setenv("HR_INVITE_CODE", "")
    body = {"name": "Eve", "email": "eve@example.com", "password": PASSWORD, "role": "HR", "employee_id": "E-9"}
    assert client.post("/auth/register", json={**body, "invite_code": ""}).status_code == 403


def test_employee_cannot_use_hr_routes(client, sign_up):
    user_id, headers = sign_up("asha")
    requests = [
        ("GET", "/payroll/all", None), ("POST", "/payroll/create", {"user_id": user_id, **PAY}),
        ("PUT", "/payroll/update/1", {"net_salary": 999999}), ("PUT", "/leave/approve/1", None),
        ("PUT", "/admin/leaves/1/approve", None), ("GET", "/admin/leaves/", None),
        ("GET", "/admin/attendance/all", None), ("GET", "/profile/employees", None),
        ("GET", "/profile/directory", None), ("GET", "/reports/payroll", None),
        ("GET", "/ai/payroll-audit", None), ("GET", "/dashboard/stats", None),
    ]
    for method, path, body in requests:
        assert client.request(method, path, json=body, headers=headers).status_code == 403, path


def test_employee_cannot_read_or_change_another_employee(client, sign_up):
    _, asha = sign_up("asha")
    ravi_id, _ = sign_up("ravi")
    for path in ("payroll", "leave", "profile"):
        assert client.get(f"/{path}/me/{ravi_id}", headers=asha).status_code == 403
    assert client.put(f"/profile/update/{ravi_id}", json={"phone": "1"}, headers=asha).status_code == 403


def test_user_id_in_the_body_is_ignored(client, sign_up):
    asha_id, asha = sign_up("asha")
    ravi_id, _ = sign_up("ravi")
    leave = client.post("/leave/apply", json={**LEAVE, "user_id": ravi_id}, headers=asha)
    checkin = client.post("/attendance/checkin", json={"user_id": ravi_id}, headers=asha)
    assert leave.json()["user_id"] == checkin.json()["user_id"] == asha_id


def test_employee_can_edit_contact_details_but_not_salary(client, sign_up):
    user_id, headers = sign_up("asha")
    url = f"/profile/update/{user_id}"
    assert client.put(url, json={"phone": "555"}, headers=headers).json()["employee_id"] == "E-asha"
    for field in ("salary_structure", "designation", "employee_id"):
        assert client.put(url, json={field: "x"}, headers=headers).status_code == 403


def test_hr_and_employee_normal_workflow(client, sign_up):
    _, hr = sign_up("hana", "HR")
    user_id, employee = sign_up("asha")
    leave_id = client.post("/leave/apply", json=LEAVE, headers=employee).json()["id"]
    assert client.put(f"/admin/leaves/{leave_id}/approve", headers=hr).json()["status"] == "Approved"
    assert client.get(f"/leave/me/{user_id}", headers=employee).json()[0]["status"] == "Approved"
    assert client.post("/payroll/create", json={"user_id": user_id, **PAY}, headers=hr).status_code == 200
    assert client.get(f"/payroll/me/{user_id}", headers=employee).json()[0]["net_salary"] == 100
    assert client.post("/attendance/checkin", headers=employee).status_code == 200
    assert client.post("/attendance/checkout", headers=employee).status_code == 200
    assert len(client.get("/attendance/me", headers=employee).json()) == 1
    people = {p["name"]: p for p in client.get("/profile/directory", headers=hr).json()}
    assert people["asha"]["status"] == "Present" and people["hana"]["role"] == "hr"
    for path in ("/dashboard/stats", "/reports/attendance", "/reports/leaves", "/reports/payroll",
                 "/ai/payroll-audit", "/admin/attendance/today", "/profile/employees"):
        assert client.get(path, headers=hr).status_code == 200, path


def test_leave_cannot_end_before_it_starts(client, sign_up):
    _, headers = sign_up("asha")
    body = {**LEAVE, "end_date": "2029-12-31"}
    assert client.post("/leave/apply", json=body, headers=headers).status_code == 422


def test_plain_text_passwords_are_upgraded(client):
    with SessionLocal() as db:
        db.add(User(name="Old", email="Old@Example.com", password=PASSWORD, role="hr", employee_id="OLD"))
        db.commit()
    hash_plain_text_passwords()
    hash_plain_text_passwords()  # running twice must not hash a hash
    login = client.post("/auth/login", json={"email": "old@example.com", "password": PASSWORD})
    assert login.status_code == 200 and login.json()["user"]["role"] == "hr"
    with SessionLocal() as db:
        assert db.query(User).one().password.startswith("$argon2")
