import sys
sys.path.insert(0, 'app')
from main import app

print("AI routes:")
for route in app.routes:
    if hasattr(route, 'path') and route.path.startswith('/ai'):
        methods = getattr(route, 'methods', set())
        print(f"  {methods} {route.path}")
