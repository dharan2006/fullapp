"""
Transcript Storage Service
Saves meeting transcripts with metadata for later processing
"""
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import logging

logger = logging.getLogger("transcript-storage")

class TranscriptStorage:
    """Manages storage of meeting transcripts"""
    
    def __init__(self, storage_dir: str = "transcripts"):
        # Use absolute path relative to this file's location
        base_dir = Path(__file__).parent.parent
        self.storage_dir = base_dir / storage_dir
        self.storage_dir.mkdir(exist_ok=True)
        logger.info(f"📁 Transcript storage initialized at: {self.storage_dir.absolute()}")
        
    def save_transcript(
        self, 
        room_name: str, 
        participants: List[str], 
        transcript_lines: List[Dict],
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Save transcript to file with metadata
        
        Args:
            room_name: Name of the meeting room
            participants: List of participant identities
            transcript_lines: List of dicts with {timestamp, speaker, text}
            metadata: Optional additional metadata
            
        Returns:
            Path to saved transcript file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{room_name}_{timestamp}.txt"
        filepath = self.storage_dir / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                # Write header
                f.write("="*80 + "\n")
                f.write("MEETING TRANSCRIPT\n")
                f.write("="*80 + "\n\n")
                
                # Write metadata
                f.write(f"Room: {room_name}\n")
                f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Participants: {', '.join(participants)}\n")
                
                if metadata:
                    f.write(f"Duration: {metadata.get('duration', 'N/A')}\n")
                    f.write(f"Total Lines: {len(transcript_lines)}\n")
                
                f.write("\n" + "="*80 + "\n\n")
                
                # Write transcript lines
                for line in transcript_lines:
                    timestamp_str = line.get('timestamp', '')
                    # Convert ISO timestamp to HH:MM:SS format
                    if timestamp_str and 'T' in timestamp_str:
                        try:
                            dt = datetime.fromisoformat(timestamp_str)
                            timestamp_str = dt.strftime('%H:%M:%S')
                        except:
                            timestamp_str = '00:00:00'
                    speaker = line.get('speaker', 'Unknown')
                    text = line.get('text', '')
                    f.write(f"[{timestamp_str}] {speaker}: {text}\n")
                
                f.write("\n" + "="*80 + "\n")
                f.write("END OF TRANSCRIPT\n")
                f.write("="*80 + "\n")
            
            
            logger.info(f"✅ Transcript saved: {filepath}")
            logger.info(f"📂 Absolute path: {filepath.absolute()}")
            logger.info(f"📂 File exists: {filepath.exists()}")
            logger.info(f"📂 File size: {filepath.stat().st_size if filepath.exists() else 'N/A'}")
            return str(filepath.absolute())

            
        except Exception as e:
            logger.error(f"❌ Failed to save transcript: {e}")
            raise
    
    def save_json_transcript(
        self,
        room_name: str,
        participants: List[str],
        transcript_lines: List[Dict],
        metadata: Optional[Dict] = None
    ) -> str:
        """Save transcript in JSON format for API consumption"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{room_name}_{timestamp}.json"
        filepath = self.storage_dir / filename
        
        data = {
            "room_name": room_name,
            "date": datetime.now().isoformat(),
            "participants": participants,
            "metadata": metadata or {},
            "transcript": transcript_lines
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ JSON transcript saved: {filepath}")
            return str(filepath.absolute())
            
        except Exception as e:
            logger.error(f"❌ Failed to save JSON transcript: {e}")
            raise
    
    def get_latest_transcript(self, room_name: str) -> Optional[str]:
        """Get the most recent transcript file for a room"""
        pattern = f"{room_name}_*.txt"
        files = sorted(self.storage_dir.glob(pattern), reverse=True)
        
        if files:
            return str(files[0].absolute())
        return None
    
    def list_transcripts(self, limit: int = 10) -> List[Dict]:
        """List recent transcripts with metadata"""
        files = sorted(self.storage_dir.glob("*.txt"), reverse=True)[:limit]
        
        transcripts = []
        for file in files:
            stat = file.stat()
            transcripts.append({
                "filename": file.name,
                "path": str(file.absolute()),
                "size": stat.st_size,
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat()
            })
        
        return transcripts
