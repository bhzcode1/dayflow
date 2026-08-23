import sys
sys.path.insert(0, '.')

# Import each router module and print its routes
from app.routes import auth, attendance, leave, dashboard, ai, admin_leave, admin_attendance, reports, employee_profile, payroll

modules = [
    ('auth', auth),
    ('attendance', attendance),
    ('leave', leave),
    ('dashboard', dashboard),
    ('ai', ai),
    ('admin_leave', admin_leave),
    ('admin_attendance', admin_attendance),
    ('reports', reports),
    ('employee_profile', employee_profile),
    ('payroll', payroll)
]

for name, module in modules:
    print(f"Module {name}:")
    print(f"  Router: {module.router}")
    print(f"  Router routes: {len(module.router.routes)}")
    for route in module.router.routes:
        if hasattr(route, 'methods'):
            print(f"    {route.methods} {route.path}")
        else:
            print(f"    {route} (no methods)")
    print()

# Now import the app and see what routes are in the app
from app.main import app
print("App routes:")
for route in app.routes:
    if hasattr(route, 'methods'):
        print(f"  {route.methods} {route.path}")
    else:
        print(f"  {route} (type: {type(route)})")
