import sys
sys.path.insert(0, '.')

from fastapi.testclient import TestClient
from app.main import app
from sqlalchemy.orm import Session
from app.database import SessionLocal
import json
from datetime import date, datetime

client = TestClient(app)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def test_auth_register():
    print("\n=== Testing Auth Register ===")
    # Use a timestamp to make email unique
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    user_data = {
        "name": f"Test User {timestamp}",
        "email": f"test{timestamp}@example.com",
        "password": "Testpass123",
        "role": "HR",
        "department": "IT",
        "employee_id": f"EMP{timestamp}"
    }
    response = client.post("/auth/register", json=user_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 201:
        print("[PASS] Register successful")
        return response.json()["user_id"], user_data["email"], user_data["password"]
    else:
        print("[FAIL] Register failed")
        return None, None, None

def test_auth_login(email, password):
    print("\n=== Testing Auth Login ===")
    login_data = {
        "email": email,
        "password": password
    }
    response = client.post("/auth/login", json=login_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Login successful")
        token = response.json()["access_token"]
        client.headers = {"Authorization": f"Bearer {token}"}
        return response.json()
    else:
        print("[FAIL] Login failed")
        return None

def test_attendance_checkin(user_id):
    print("\n=== Testing Attendance Check-in ===")
    attendance_data = {
        "user_id": user_id
    }
    response = client.post("/attendance/checkin", json=attendance_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Check-in successful")
        return response.json()["id"]
    else:
        print("[FAIL] Check-in failed")
        return None

def test_attendance_checkout(user_id):
    print("\n=== Testing Attendance Check-out ===")
    attendance_data = {
        "user_id": user_id
    }
    response = client.post("/attendance/checkout", json=attendance_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Check-out successful")
        return response.json()["id"]
    else:
        print("[FAIL] Check-out failed")
        return None

def test_attendance_me(user_id):
    print("\n=== Testing Attendance Me ===")
    response = client.get(f"/attendance/me?user_id={user_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Attendance me successful")
        return True
    else:
        print("[FAIL] Attendance me failed")
        return False

def test_leave_apply(user_id):
    print("\n=== Testing Leave Apply ===")
    leave_data = {
        "user_id": user_id,
        "leave_type": "Vacation",
        "start_date": "2026-08-25",
        "end_date": "2026-08-27",
        "reason": "Test leave"
    }
    response = client.post("/leave/apply", json=leave_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Leave apply successful")
        return response.json()["id"]
    else:
        print("[FAIL] Leave apply failed")
        return None

def test_leave_me(user_id):
    print("\n=== Testing Leave Me ===")
    response = client.get(f"/leave/me/{user_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Leave me successful")
        return True
    else:
        print("[FAIL] Leave me failed")
        return False

def test_leave_approve(leave_id):
    print("\n=== Testing Leave Approve ===")
    response = client.put(f"/leave/approve/{leave_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Leave approve successful")
        return True
    else:
        print("[FAIL] Leave approve failed")
        return False

def test_admin_leaves():
    print("\n=== Testing Admin Leaves (GET) ===")
    response = client.get("/admin/leaves")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Admin leaves get successful")
        return True
    else:
        print("[FAIL] Admin leaves get failed")
        return False

def test_admin_leave_approve(leave_id):
    print("\n=== Testing Admin Leave Approve ===")
    response = client.put(f"/admin/leaves/{leave_id}/approve")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Admin leave approve successful")
        return True
    else:
        print("[FAIL] Admin leave approve failed")
        return False

def test_admin_leave_reject(leave_id):
    print("\n=== Testing Admin Leave Reject ===")
    response = client.put(f"/admin/leaves/{leave_id}/reject")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Admin leave reject successful")
        return True
    else:
        print("[FAIL] Admin leave reject failed")
        return False

def test_profile_me(user_id):
    print("\n=== Testing Profile Me ===")
    response = client.get("/profile/me")
    if response.status_code == 404:
        # Profile does not exist, create it
        update_data = {
            "employee_id": f"EMP{user_id:03d}",
            "phone": "1234567890",
            "address": "Test Address",
            "designation": "Test Designer"
        }
        response = client.put("/profile/update", json=update_data)
        # Now get the profile
        response = client.get("/profile/me")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Profile me successful")
        return True
    else:
        print("[FAIL] Profile me failed")
        return False

def test_profile_update(user_id):
    print("\n=== Testing Profile Update ===")
    # First get the profile to see if it exists
    response = client.get("/profile/me")
    if response.status_code == 200:
        profile = response.json()
        # Update some fields
        update_data = {
            "phone": "1234567890",
            "address": "Test Address",
            "designation": "Test Designer",
            # Note: employee_id is required for creation, but if profile exists, we can update without it?
            # The update schema does not require employee_id, so we can omit.
        }
    else:
        # If profile does not exist, we need to provide employee_id to create
        update_data = {
            "employee_id": f"EMP{user_id:03d}",
            "phone": "1234567890",
            "address": "Test Address",
            "designation": "Test Designer"
        }
    response = client.put("/profile/update", json=update_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Profile update successful")
        return True
    else:
        print("[FAIL] Profile update failed")
        return False

def test_profile_employees():
    print("\n=== Testing Profile Employees ===")
    response = client.get("/profile/employees")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Profile employees successful")
        return True
    else:
        print("[FAIL] Profile employees failed")
        return False

def test_payroll_create(user_id):
    print("\n=== Testing Payroll Create ===")
    payroll_data = {
        "user_id": user_id,
        "basic_salary": 5000.0,
        "allowances": 500.0,
        "deductions": 200.0,
        "net_salary": 5300.0,
        "month": "2026-08"
    }
    response = client.post("/payroll/create", json=payroll_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Payroll create successful")
        return response.json()["id"]
    else:
        print("[FAIL] Payroll create failed")
        return None

def test_payroll_me(user_id):
    print("\n=== Testing Payroll Me ===")
    response = client.get(f"/payroll/me/{user_id}")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Payroll me successful")
        return True
    else:
        print("[FAIL] Payroll me failed")
        return False

def test_payroll_all():
    print("\n=== Testing Payroll All ===")
    response = client.get("/payroll/all")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Payroll all successful")
        return True
    else:
        print("[FAIL] Payroll all failed")
        return False

def test_payroll_update(payroll_id):
    print("\n=== Testing Payroll Update ===")
    update_data = {
        "basic_salary": 5200.0,
        "allowances": 600.0,
        "deductions": 250.0,
        "net_salary": 5550.0
    }
    response = client.put(f"/payroll/update/{payroll_id}", json=update_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Payroll update successful")
        return True
    else:
        print("[FAIL] Payroll update failed")
        return False

def test_dashboard_stats():
    print("\n=== Testing Dashboard Stats ===")
    response = client.get("/dashboard/stats")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] Dashboard stats successful")
        return True
    else:
        print("[FAIL] Dashboard stats failed")
        return False

def test_ai_payroll_audit():
    print("\n=== Testing AI Payroll Audit ===")
    response = client.get("/ai/payroll-audit")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    if response.status_code == 200:
        print("[PASS] AI payroll audit successful")
        return True
    else:
        print("[FAIL] AI payroll audit failed")
        return False

def test_ai_leave_approval():
    print("\n=== Testing AI Leave Approval ===")
    # We need a user_id that exists. We'll use the user we created earlier.
    # For now, we'll use a dummy user_id and expect 404 or validation error.
    # Better to create a user first.
    # We'll skip this test for now and rely on the user creation in auth test.
    print("Skipping AI leave approval test for now (will be tested after user creation)")
    return True

if __name__ == "__main__":
    # We'll run the tests in order, capturing any errors.
    results = {}

    # Auth
    user_id, email, password = test_auth_register()
    if user_id:
        login_result = test_auth_login(email, password)
        results["auth_register"] = user_id is not None
        results["auth_login"] = login_result is not None
    else:
        results["auth_register"] = False
        results["auth_login"] = False

    if user_id:
        # Attendance
        checkin_id = test_attendance_checkin(user_id)
        if checkin_id:
            checkout_id = test_attendance_checkout(user_id)
            results["attendance_checkin"] = checkin_id is not None
            results["attendance_checkout"] = checkout_id is not None
        else:
            results["attendance_checkin"] = False
            results["attendance_checkout"] = False
        results["attendance_me"] = test_attendance_me(user_id)

        # Leave
        leave_id = test_leave_apply(user_id)
        if leave_id:
            results["leave_apply"] = leave_id is not None
            results["leave_me"] = test_leave_me(user_id)
            results["leave_approve"] = test_leave_approve(leave_id)
            # For admin leave approve/reject, we need a leave that is pending.
            # Since we just approved it, it's no longer pending. Let's create another leave for admin tests.
            leave_id2 = test_leave_apply(user_id)
            if leave_id2:
                results["admin_leaves"] = test_admin_leaves()
                results["admin_leave_approve"] = test_admin_leave_approve(leave_id2)
                # After approving, we can reject another one? We'll create a third.
                leave_id3 = test_leave_apply(user_id)
                if leave_id3:
                    results["admin_leave_reject"] = test_admin_leave_reject(leave_id3)
                else:
                    results["admin_leave_reject"] = False
            else:
                results["admin_leaves"] = False
                results["admin_leave_approve"] = False
                results["admin_leave_reject"] = False
        else:
            results["leave_apply"] = False
            results["leave_me"] = False
            results["leave_approve"] = False
            results["admin_leaves"] = False
            results["admin_leave_approve"] = False
            results["admin_leave_reject"] = False

        # Profile
        results["profile_me"] = test_profile_me(user_id)
        results["profile_update"] = test_profile_update(user_id)
        results["profile_employees"] = test_profile_employees()

        # Payroll
        payroll_id = test_payroll_create(user_id)
        if payroll_id:
            results["payroll_create"] = payroll_id is not None
            results["payroll_me"] = test_payroll_me(user_id)
            results["payroll_all"] = test_payroll_all()
            results["payroll_update"] = test_payroll_update(payroll_id)
        else:
            results["payroll_create"] = False
            results["payroll_me"] = False
            results["payroll_all"] = False
            results["payroll_update"] = False

        # Dashboard
        results["dashboard_stats"] = test_dashboard_stats()

        # AI
        results["ai_payroll_audit"] = test_ai_payroll_audit()
        # AI leave approval will be tested separately if we have a user
        # We'll test it with the user we created
        if user_id:
            # We need to create a leave approval request
            # We'll do it here
            print("\n=== Testing AI Leave Approval (with data) ===")
            leave_req = {
                "user_id": user_id,
                "leave_type": "Vacation",
                "start_date": "2026-08-25",
                "end_date": "2026-08-27",
                "reason": "Test"
            }
            response = client.post("/ai/leave-approval", json=leave_req)
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
            if response.status_code == 200:
                print("[PASS] AI leave approval successful")
                results["ai_leave_approval"] = True
            else:
                print("[FAIL] AI leave approval failed")
                results["ai_leave_approval"] = False
        else:
            results["ai_leave_approval"] = False
    else:
        # If user creation failed, skip dependent tests
        print("Skipping dependent tests due to auth register failure")
        for key in ["auth_login", "attendance_checkin", "attendance_checkout", "attendance_me",
                    "leave_apply", "leave_me", "leave_approve", "admin_leaves", "admin_leave_approve",
                    "admin_leave_reject", "profile_me", "profile_update", "profile_employees",
                    "payroll_create", "payroll_me", "payroll_all", "payroll_update",
                    "dashboard_stats", "ai_payroll_audit", "ai_leave_approval"]:
            results[key] = False

    # Print summary
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    for test, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"{test:30} {status}")

    # Count passes
    passes = sum(1 for v in results.values() if v)
    total = len(results)
    print(f"\nTotal: {passes}/{total} passed")

    if passes < total:
        sys.exit(1)
    else:
        sys.exit(0)