import sys
sys.path.insert(0, r'c:\Users\dhara\Documents\fullApp\meeting-intelligence')

from api.main import app

print("=" * 80)
print("REGISTERED ROUTES:")
print("=" * 80)
for route in app.routes:
    if hasattr(route, 'path') and hasattr(route, 'methods'):
        print(f"{list(route.methods)[0] if route.methods else 'GET':6} {route.path}")
print("=" * 80)

# Check specifically for our route
transcript_route = [r for r in app.routes if hasattr(r, 'path') and 'process-transcript' in r.path]
if transcript_route:
    print("\n✅ FOUND process-transcript route!")
    print(f"   Path: {transcript_route[0].path}")
    print(f"   Methods: {transcript_route[0].methods}")
else:
    print("\n❌ process-transcript route NOT FOUND!")
