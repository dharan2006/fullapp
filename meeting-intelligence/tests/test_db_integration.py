from fastapi.testclient import TestClient
from api.main import app
from database.connection import SessionLocal
from database.models import Meeting, Analysis, Security
import os

client = TestClient(app)

def test_db_read_api():
    print("🚀 Starting Database API Integration Test...")
    
    # 1. Direct DB Check
    db = SessionLocal()
    meetings_count = db.query(Meeting).count()
    print(f"📊 Total Meetings in DB: {meetings_count}")
    
    if meetings_count == 0:
        print("⚠️ Warning: No meetings found in DB. Did migration run?")
    
    # 2. Test List API
    print("2. Testing /meetings (List)...")
    response = client.get("/api/v1/meetings/")
    
    if response.status_code != 200:
        print(f"❌ Failed to list meetings: {response.text}")
        return
        
    data = response.json()
    print(f"   API returned {len(data)} meetings.")
    
    if len(data) > 0:
        first_meeting_id = data[0]['meeting_id']
        print(f"   Testing fetch for ID: {first_meeting_id}")
        
        # 3. Test Get Meeting API
        print(f"3. Testing /meetings/{first_meeting_id}...")
        detail_response = client.get(f"/api/v1/meetings/{first_meeting_id}")
        
        if detail_response.status_code == 200:
            print("   ✅ Fetch successful")
            # Verify structure
            detail = detail_response.json()
            if detail['meeting_id'] == first_meeting_id:
                print("   ✅ ID matches")
            else:
                print("   ❌ ID mismatch")
        elif detail_response.status_code == 403:
             print("   ⚠️ Access denied (expected if private/shared without token)")
             # Try to share and get token
             print("4. Testing Share Logic via DB...")
             share_res = client.post(f"/api/v1/meetings/{first_meeting_id}/share", json={"meeting_id": first_meeting_id, "expires_in_days": 1})
             if share_res.status_code == 200:
                 token = share_res.json()['share_token']
                 print(f"   Generated Token: {token}")
                 # Retry fetch
                 retry_res = client.get(f"/api/v1/meetings/{first_meeting_id}?token={token}")
                 if retry_res.status_code == 200:
                     print("   ✅ Access with DB-generated token successful")
                 else:
                     print(f"   ❌ Access failed even with token: {retry_res.status_code}")
             else:
                 print(f"   ❌ Share failed: {share_res.text}")
        else:
            print(f"   ❌ Fetch failed: {detail_response.status_code}")
            
    print("\n✅ API Integration Tests Completed.")

if __name__ == "__main__":
    test_db_read_api()
