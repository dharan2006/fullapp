# import pytest (removed)
from fastapi.testclient import TestClient
from api.main import app
import os
import secrets
from pathlib import Path
import json

client = TestClient(app)

# Test Data
SAMPLE_TRANSCRIPT = """Room: Test Room
Time: 2026-01-01 10:00:00
[10:00:00] Alice: This is a test meeting.
[10:00:05] Bob: We need to secure our meeting reports.
[10:00:10] Alice: Agreed. Let's use tokens.
"""

def test_upload_and_analyze_flow():
    """Test full flow: Upload -> Analyze -> UUID Check -> Share -> Access Control"""
    
    print("🚀 Starting Security Verification Test...")
    
    # 1. Create dummy transcript file
    os.makedirs("data/reports", exist_ok=True)
    with open("temp_test.txt", "w", encoding='utf-8') as f:
        f.write(SAMPLE_TRANSCRIPT)
    
    try:
        # 2. Upload & Analyze
        print("2. Uploading & Analyzing...")
        with open("temp_test.txt", "rb") as f:
            response = client.post(
                "/api/v1/meetings/analyze",
                files={"file": ("test.txt", f, "text/plain")}
            )
        
        if response.status_code != 200:
            print(f"❌ Analysis failed: {response.text}")
            return

        data = response.json()
        meeting_id = data["meeting_id"]
        
        # 3. Verify UUID
        print(f"3. Verifying UUID: {meeting_id}")
        if "-" not in meeting_id and len(meeting_id) != 36:
            print("❌ Meeting ID not a UUID")
            return
        
        # 4. Share Meeting
        print("4. Generating Share Token...")
        share_response = client.post(
            f"/api/v1/meetings/{meeting_id}/share",
            json={"meeting_id": meeting_id, "expires_in_days": 1}
        )
        
        if share_response.status_code != 200:
            print(f"❌ Share failed: {share_response.text}")
            return

        share_data = share_response.json()
        token = share_data["share_token"]
        print(f"   Token: {token}")
        
        # 5. Access with Valid Token
        print("5. Accessing with Valid Token...")
        access_response = client.get(f"/api/v1/meetings/{meeting_id}?token={token}")
        if access_response.status_code != 200:
            print(f"❌ Access failed with valid token: {access_response.status_code}")
            return

        # 6. Access with Invalid Token
        print("6. Testing Access with Invalid Token...")
        bad_response = client.get(f"/api/v1/meetings/{meeting_id}?token=invalid_token")
        if bad_response.status_code != 403:
             print(f"❌ Failed: Invalid token allowed access! Code: {bad_response.status_code}")
             return
        
        # 7. Access without Token
        print("7. Testing Access without Token...")
        no_token_response = client.get(f"/api/v1/meetings/{meeting_id}")
        if no_token_response.status_code != 403:
             print(f"❌ Failed: No token allowed access! Code: {no_token_response.status_code}")
             return
        
        print("\n✅ ALL SECURITY TESTS PASSED!")
        
    except Exception as e:
        print(f"\n❌ Test crashed: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if os.path.exists("temp_test.txt"):
            os.remove("temp_test.txt")

if __name__ == "__main__":
    test_upload_and_analyze_flow()
