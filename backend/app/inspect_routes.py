import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app

def list_routes(app):
    routes = []
    for route in app.routes:
        # Handle IncludedRouter (router included via include_router)
        if hasattr(route, 'router'):
            # This is an IncludedRouter
            for sub_route in route.router.routes:
                if hasattr(sub_route, 'methods') and hasattr(sub_route, 'path'):
                    # Combine the prefix from the IncludedRouter? The IncludedRouter has a 'path' attribute? Actually the IncludedRouter is a Starlette Router.
                    # We can get the prefix from the route.path_regex? Let's just get the path from sub_route and see if we need to adjust.
                    # For simplicity, we can get the OpenAPI paths.
                    pass
        elif hasattr(route, 'methods') and hasattr(route, 'path'):
            routes.append((route.methods, route.path))
    return routes

# Simpler: use OpenAPI
openapi = app.openapi()
paths = openapi.get('paths', {})
print("Paths in OpenAPI schema:")
for path, methods in paths.items():
    print(f"  {path}: {list(methods.keys())}")

print("\nChecking for /auth/register:")
if '/auth/register' in paths:
    print("  Found!")
    print("  Methods:", list(paths['/auth/register'].keys()))
else:
    print("  NOT FOUND")