import sys
from unittest.mock import MagicMock

# Mock services BEFORE modules are imported
sys.modules['services.llm_service'] = MagicMock()
sys.modules['services.graph_service'] = MagicMock()
sys.modules['services.report_service'] = MagicMock()
sys.modules['services.ingestion_service'] = MagicMock()
sys.modules['services.chunking_service'] = MagicMock()

# Mock Config with real values for primitives
mock_settings = MagicMock()
mock_settings.LOG_LEVEL = "INFO"
sys.modules['config.settings'] = mock_settings
sys.modules['utils.logger'] = MagicMock() # Mock logger entirely to avoid noise

from fastapi.testclient import TestClient
from database.connection import SessionLocal
from database.models import Meeting
try:
    from api.main import app
except ImportError:
    # If imports fail inside main or routes due to our heavy mocking
    # We might need to be more careful. 
    # But usually mocking the service modules is enough if `api.routes.meetings` imports them.
    # Let's try to fix imports if they are imported 'from'
    print(" Import Error during mocking, trying manual patch")
    pass

client = TestClient(app)

def test_db_read_api():
    print("🚀 Starting MOCKED Database API Integration Test...", flush=True)
    
    # 1. Direct DB Check
    db = SessionLocal()
    meetings_count = db.query(Meeting).count()
    print(f"📊 Total Meetings in DB: {meetings_count}", flush=True)
    
    # 2. Test List API
    response = client.get("/api/v1/meetings/")
    print(f"List API Status: {response.status_code}", flush=True)
    
    if response.status_code == 200:
        data = response.json()
        print(f"   API returned {len(data)} meetings.", flush=True)
        if len(data) > 0:
            mid = data[0]['meeting_id']
            # Test Get
            r2 = client.get(f"/api/v1/meetings/{mid}")
            print(f"Get Detail Status: {r2.status_code}", flush=True)
            
            # Test Share
            r3 = client.post(f"/api/v1/meetings/{mid}/share", json={"meeting_id": mid, "expires_in_days": 1})
            print(f"Share Status: {r3.status_code}", flush=True)
            if r3.status_code == 200:
                print(f"Share Token: {r3.json().get('share_token')}", flush=True)
    
    print("\n✅ Mocked Tests Completed.", flush=True)

if __name__ == "__main__":
    test_db_read_api()
