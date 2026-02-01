from sqlalchemy.orm import Session
from database.models import Meeting, Security, Analysis
from database.connection import SessionLocal
import json
from datetime import datetime
import uuid

class DBService:
    def __init__(self):
        pass

    def get_db(self):
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    def create_meeting(self, db: Session, meeting_data: dict, report: dict):
        """
        Store meeting metadata and full report in DB.
        """
        # 1. Create Meeting
        # Use existing meeting_id if provided (e.g. from graph service or upstream)
        meeting_id = report.meeting_id
        
        # Get participants from meeting_data if available
        participants = ''
        if hasattr(meeting_data, 'speakers') and meeting_data.speakers:
            participants = ','.join(meeting_data.speakers)
        elif hasattr(meeting_data, 'meeting_metadata') and meeting_data.meeting_metadata:
            if meeting_data.meeting_metadata.participants:
                participants = ','.join(meeting_data.meeting_metadata.participants)
        
        db_meeting = Meeting(
            id=meeting_id,
            meeting_name=meeting_data.room_id,
            room_id=meeting_data.room_id,
            meeting_time=meeting_data.meeting_time,
            participants=participants,
            duration=getattr(meeting_data, 'duration', 0),
            status='completed'
        )
        db.add(db_meeting)
        
        # 2. Store Analysis (Report JSON)
        # We serialize the report object to dict then JSON
        # Assuming 'report' object has a to_dict method or is pydantic
        # If it's a Pydantic model turned object, we need to handle it.
        # Based on previous code, report is a MeetingReport object.
        
        # For saving, we use the dict representation that was utilized for JSON saving
        # Convert dataclass to dict if needed
        import dataclasses
        if dataclasses.is_dataclass(report):
             report_dict = dataclasses.asdict(report)
        else:
             report_dict = report.to_dict() if hasattr(report, 'to_dict') else report.__dict__
        
        # Serialize datetime objects to strings for JSON storage
        def serialize_item(item):
            if isinstance(item, datetime):
                return item.isoformat()
            if isinstance(item, list):
                return [serialize_item(i) for i in item]
            if isinstance(item, dict):
                return {k: serialize_item(v) for k, v in item.items()}
            return item
            
        report_dict = serialize_item(report_dict)
        
        db_analysis = Analysis(
            meeting_id=meeting_id,
            report_content=report_dict
        )
        db.add(db_analysis)
        
        # 3. Check for existing security info in report (migration case)
        if 'security' in report_dict:
            sec_info = report_dict['security']
            db_security = Security(
                meeting_id=meeting_id,
                share_token=sec_info.get('share_token'),
                expires_at=datetime.fromisoformat(sec_info.get('expires_at')) if sec_info.get('expires_at') else None
            )
            db.add(db_security)
            
        db.commit()
        db.refresh(db_meeting)
        return db_meeting

    def create_placeholder_meeting(self, db: Session, meeting_id: str, room_name: str = None):
        """Create a placeholder meeting with 'Processing' status"""
        db_meeting = Meeting(
            id=meeting_id,
            meeting_name=room_name or "Processing...",
            room_id=room_name or "Processing...",
            meeting_time=datetime.utcnow().isoformat(),
            status='processing',
            created_at=datetime.utcnow()
        )
        db.add(db_meeting)
        
        # Also create Analysis placeholder so get_meeting doesn't 404 on join
        db_analysis = Analysis(
            meeting_id=meeting_id,
            report_content={"status": "processing", "meeting_id": meeting_id}
        )
        db.add(db_analysis)
        
        db.commit()
        return db_meeting

    def update_meeting_complete(self, db: Session, meeting_id: str, meeting_data: dict, report: dict):
        """Update placeholder meeting with final data"""
        db_meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
        if not db_meeting:
            # Fallback if not found
            return self.create_meeting(db, meeting_data, report)

        # Get participants
        participants = ''
        if hasattr(meeting_data, 'speakers') and meeting_data.speakers:
            participants = ','.join(meeting_data.speakers)
        elif hasattr(meeting_data, 'meeting_metadata') and meeting_data.meeting_metadata:
            if meeting_data.meeting_metadata.participants:
                participants = ','.join(meeting_data.meeting_metadata.participants)

        # Update metadata
        db_meeting.meeting_name = meeting_data.room_id
        db_meeting.room_id = meeting_data.room_id
        db_meeting.meeting_time = meeting_data.meeting_time
        db_meeting.participants = participants
        db_meeting.duration = getattr(meeting_data, 'duration', 0)
        db_meeting.status = 'completed'
        db_meeting.updated_at = datetime.utcnow()
        
        # Update Analysis
        db_analysis = db.query(Analysis).filter(Analysis.meeting_id == meeting_id).first()
        
        # Serialize report logic
        import dataclasses
        if dataclasses.is_dataclass(report):
             report_dict = dataclasses.asdict(report)
        else:
             report_dict = report.to_dict() if hasattr(report, 'to_dict') else report.__dict__
        
        def serialize_item(item):
            if isinstance(item, datetime):
                return item.isoformat()
            if isinstance(item, list):
                return [serialize_item(i) for i in item]
            if isinstance(item, dict):
                return {k: serialize_item(v) for k, v in item.items()}
            return item
            
        report_dict = serialize_item(report_dict)
        
        if db_analysis:
            db_analysis.report_content = report_dict
        else:
            db_analysis = Analysis(meeting_id=meeting_id, report_content=report_dict)
            db.add(db_analysis)
            
        db.commit()
        return db_meeting

    def get_meeting(self, db: Session, meeting_id: str):
        return db.query(Meeting).filter(Meeting.id == meeting_id).first()

    def get_analysis(self, db: Session, meeting_id: str):
        return db.query(Analysis).filter(Analysis.meeting_id == meeting_id).first()
        
    def get_security(self, db: Session, meeting_id: str):
        return db.query(Security).filter(Security.meeting_id == meeting_id).first()

    def create_share_token(self, db: Session, meeting_id: str, days: int = 7):
        import secrets
        from datetime import timedelta
        
        token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(days=days)
        
        # Check if security entry exists
        db_security = db.query(Security).filter(Security.meeting_id == meeting_id).first()
        
        if db_security:
            db_security.share_token = token
            db_security.expires_at = expires_at
            db_security.generated_at = datetime.utcnow()
        else:
            db_security = Security(
                meeting_id=meeting_id,
                share_token=token,
                expires_at=expires_at
            )
            db.add(db_security)
        
        db.commit()
        db.refresh(db_security)
        return db_security

    def delete_meeting(self, db: Session, meeting_id: str) -> bool:
        """Delete a meeting and all associated data"""
        try:
            # Delete associated records first (maintain referential integrity)
            db.query(Analysis).filter(Analysis.meeting_id == meeting_id).delete()
            db.query(Security).filter(Security.meeting_id == meeting_id).delete()
            
            # Delete the meeting itself
            result = db.query(Meeting).filter(Meeting.id == meeting_id).delete()
            db.commit()
            
            return result > 0
        except Exception as e:
            db.rollback()
            raise e

    def get_all_meetings(self, db: Session, limit: int = 50, offset: int = 0):
        """Get all meetings with pagination"""
        return db.query(Meeting).order_by(Meeting.created_at.desc()).offset(offset).limit(limit).all()

    def get_meeting_count(self, db: Session) -> int:
        """Get total meeting count"""
        return db.query(Meeting).count()
