import json
from pathlib import Path
from datetime import datetime
from database.connection import SessionLocal
from database.models import Meeting, Analysis, Security, Transcript

def migrate_json_to_db():
    print("🚀 Starting migration from JSON to SQLite...")
    
    db = SessionLocal()
    reports_dir = Path("data/reports")
    
    if not reports_dir.exists():
        print("No reports directory found. Skipping.")
        return

    count = 0
    errors = 0
    
    for json_file in reports_dir.glob("*_report.json"):
        try:
            print(f"Processing {json_file.name}...")
            
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            meeting_id = data['meeting_info']['meeting_id']
            
            # Check if already exists
            if db.query(Meeting).filter(Meeting.id == meeting_id).first():
                print(f"  Skipping {meeting_id} (already exists)")
                continue
                
            # Create Meeting
            db_meeting = Meeting(
                id=meeting_id,
                meeting_name=data['meeting_info']['room'],
                room_id=data['meeting_info']['room'],
                meeting_time=data['meeting_info']['time'],
                created_at=datetime.fromisoformat(data['meeting_info']['generated_at'])
            )
            db.add(db_meeting)
            
            # Create Analysis (Store full JSON)
            db_analysis = Analysis(
                meeting_id=meeting_id,
                report_content=data
            )
            db.add(db_analysis)
            
            # Create Security (if exists)
            if 'security' in data:
                sec = data['security']
                db_security = Security(
                    meeting_id=meeting_id,
                    share_token=sec.get('share_token'),
                    expires_at=datetime.fromisoformat(sec.get('expires_at')) if sec.get('expires_at') else None,
                    generated_at=datetime.fromisoformat(sec.get('generated_at')) if sec.get('generated_at') else datetime.utcnow()
                )
                db.add(db_security)
            
            db.commit()
            count += 1
            
        except Exception as e:
            print(f"❌ Error processing {json_file.name}: {e}")
            db.rollback()
            errors += 1
            
    db.close()
    print(f"\n✅ Migration Complete: {count} migrated, {errors} errors.")

if __name__ == "__main__":
    migrate_json_to_db()
