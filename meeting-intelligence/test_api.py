"""
Test script for Pi Intelligent API
Uploads a transcript and polls for results
"""
import requests
import time
import json
from pathlib import Path

# Configuration
TRANSCRIPT_PATH = r"C:\Users\dhara\Desktop\eventtranscript.txt"
API_BASE_URL = "http://localhost:8000/api/v1/meetings"

def test_api():
    print("📤 Uploading transcript...")
    print(f"File: {TRANSCRIPT_PATH}")
    print()
    
    # Check if file exists
    if not Path(TRANSCRIPT_PATH).exists():
        print(f"❌ Error: File not found at {TRANSCRIPT_PATH}")
        return
    
    try:
        # Upload transcript
        with open(TRANSCRIPT_PATH, 'rb') as f:
            response = requests.post(
                f"{API_BASE_URL}/analyze",
                files={"file": ("eventtranscript.txt", f, "text/plain")}
            )
        
        if response.status_code != 200:
            print(f"❌ Upload failed: {response.text}")
            return
        
        data = response.json()
        job_id = data["job_id"]
        
        print("✅ Upload successful!")
        print(f"Job ID: {job_id}")
        print(f"Status: {data['status']}")
        print(f"Queue Size: {data.get('queue_size', 0)}")
        print()
        
        # Poll for status
        print("⏳ Polling for status...")
        print()
        
        max_attempts = 60  # 2 minutes max
        attempt = 0
        
        while attempt < max_attempts:
            time.sleep(2)
            attempt += 1
            
            status_response = requests.get(f"{API_BASE_URL}/status/{job_id}")
            
            if status_response.status_code != 200:
                print(f"❌ Status check failed: {status_response.text}")
                break
            
            status_data = status_response.json()
            status = status_data["status"]
            
            if status == "queued":
                position = status_data.get("position", 0)
                print(f"📋 In queue (position: {position})...")
            
            elif status == "processing":
                print("⚙️  Processing...")
            
            elif status == "complete":
                print()
                print("=" * 60)
                print("✅ ANALYSIS COMPLETE!")
                print("=" * 60)
                print()
                
                result = status_data["result"]
                
                # Meeting Info
                print("📊 MEETING INFORMATION")
                print("-" * 60)
                print(f"Topic: {result['time_blocks'][0]['main_topic']}")
                print(f"Participants: {', '.join(result['meeting_info']['participants'])}")
                print(f"Meeting ID: {result['meeting_info']['meeting_id']}")
                print()
                
                # Summary
                print("📈 SUMMARY")
                print("-" * 60)
                print(f"Key Points: {len(result['time_blocks'][0]['key_points'])}")
                print(f"Decisions: {result['summary']['total_decisions']}")
                print(f"Action Items: {result['summary']['total_action_items']}")
                print()
                
                # Key Discussion Points
                print("💬 KEY DISCUSSION POINTS")
                print("-" * 60)
                for i, point in enumerate(result['time_blocks'][0]['key_points'], 1):
                    print(f"{i}. {point}")
                print()
                
                # Decisions
                print("⚖️  KEY DECISIONS")
                print("-" * 60)
                for i, decision in enumerate(result['time_blocks'][0]['decisions'], 1):
                    print(f"{i}. {decision['decision']}")
                    if decision.get('rationale') and decision['rationale'] != "No rationale provided":
                        print(f"   → Rationale: {decision['rationale']}")
                print()
                
                # Action Items
                print("✅ ACTION ITEMS")
                print("-" * 60)
                for i, action in enumerate(result['time_blocks'][0]['action_items'], 1):
                    print(f"{i}. {action['task']}")
                    print(f"   Assigned to: {action.get('assigned_to', 'Unassigned')}")
                    if action.get('deadline') and action['deadline'] != 'Not specified':
                        print(f"   Deadline: {action['deadline']}")
                print()
                
                # Timeline Events
                if result['time_blocks'][0].get('timeline_events'):
                    print("📅 TIMELINE EVENTS")
                    print("-" * 60)
                    for i, event in enumerate(result['time_blocks'][0]['timeline_events'], 1):
                        print(f"{i}. {event['event']}")
                        print(f"   When: {event['when']}")
                        print(f"   Type: {event['type']}")
                    print()
                
                print("=" * 60)
                print("🎉 Test completed successfully!")
                print("=" * 60)
                
                break
            
            elif status == "failed":
                print()
                print("❌ ANALYSIS FAILED!")
                print(f"Error: {status_data.get('error', 'Unknown error')}")
                break
        
        if attempt >= max_attempts:
            print()
            print("⏱️  Timeout: Analysis took too long")
    
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to API server")
        print("Make sure the backend is running on http://localhost:8000")
    
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_api()
