import sys
sys.path.insert(0, '.')
from app.main import app
print('Routes:')
for r in app.routes:
    print(getattr(r, 'methods', set()), getattr(r, 'path', ''))