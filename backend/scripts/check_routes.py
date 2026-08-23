import sys
sys.path.insert(0, '.')

from app.main import app

print('Registered routes:')
for route in app.routes:
    if hasattr(route, 'methods'):
        print(f"{route.methods} {route.path}")
    else:
        print(f"{route.path} (no methods)")

# Also print the routers that were included
print('\\nChecking routers:')
from .routes import auth, attendance, leave, dashboard, ai, admin_leave, admin_attendance, reports, employee_profile, payroll
print('auth.router:', auth.router)
print('attendance.router:', attendance.router)
print('leave.router:', leave.router)
print('dashboard.router:', dashboard.router)
print('ai.router:', ai.router)
print('admin_leave.router:', admin_leave.router)
print('admin_attendance.router:', admin_attendance.router)
print('reports.router:', reports.router)
print('employee_profile.router:', employee_profile.router)
print('payroll.router:', payroll.router)