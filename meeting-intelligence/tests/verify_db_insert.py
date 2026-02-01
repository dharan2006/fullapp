import sys
import os
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import SessionLocal, Base, engine
from database.models import Meeting, Analysis
from services.db_service import DBService
from models.schemas import MeetingReport, TranscriptData

# Re-create tables for test
Base.metadata.create_all(bind=engine)

def verify_db_insert():
    print("🚀 Starting API/DB Logic Verification...")
    
    db_service = DBService()
    db = SessionLocal()
    
    try:
        # 1. Create Mock Data (replicating the failure scenario)
        meeting_id = f"test_meeting_{datetime.now().strftime('%H%M%S')}"
        
        transcript_data = TranscriptData(
            room_id="Test Room",
            meeting_time="2026-01-03 10:00:00",
            lines=[],  # Required field
            speakers=["Alice", "Bob"],
            raw_text="Test transcript" # Optional but good to have
        )
        
        # Helper to create a dummy report object similar to what ReportService generates
        # IMPORTANT: generated_at is a datetime object, which caused the crash
        report = MeetingReport(
            meeting_id=meeting_id,
            room_id="Test Room",
            meeting_time="2026-01-03 10:00:00",
            speakers=["Alice", "Bob"],
            time_blocks=[],
            total_actions=5,
            total_decisions=2,
            generated_at=datetime.now() # <--- This was the culprit
        )
        
        print(f"📝 Attempting to save meeting {meeting_id} to DB...")
        
        # 2. Call the DB Service (this executes the fix we made)
        db_meeting = db_service.create_meeting(db, transcript_data, report)
        
        print("✅ create_meeting returned successfully!")
        
        # 3. Verify Data in DB
        print("🔍 Verifying data persistence...")
        stored_analysis = db_service.get_analysis(db, meeting_id)
        
        if stored_analysis:
            print("✅ Analysis record found.")
            content = stored_analysis.report_content
            # Check if datetime was serialized
            gen_at = content.get('generated_at')
            print(f"   Stored 'generated_at': {gen_at} (Type: {type(gen_at)})")
            
            if isinstance(gen_at, str):
                print("✅ Datetime JSON serialization CONFIRMED working.")
            else:
                print("❌ Datetime serialization FAILED (not a string).")
        else:
            print("❌ Analysis record NOT found.")

    except Exception as e:
        print(f"❌ TEST FAILED with Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    verify_db_insert()
