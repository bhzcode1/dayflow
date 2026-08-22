import sys
sys.path.insert(0, '.')
from app.main import app
import json
openapi = app.openapi()
print(json.dumps(openapi, indent=2)[:2000])
# Check paths
paths = openapi.get('paths', {})
print('\nPaths found:')
for path in paths:
    print(path)