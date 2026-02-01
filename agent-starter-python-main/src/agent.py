import logging
import os
import asyncio
import json
import numpy as np
import io
import wave
from datetime import datetime
from typing import Dict, Optional
from transcript_storage import TranscriptStorage

from dotenv import load_dotenv
from livekit import rtc, agents
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli

# Load environment variables
load_dotenv(".env.local")

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger("translation-agent")

# Fix for Windows crashes
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# ============================================================================
# GLOBAL MODEL CACHE
# ============================================================================
MODELS = {
    "whisper": None
}

def load_models():
    """Load AI models once at startup"""
    if MODELS["whisper"] is not None:
        return

    logger.info("📦 Loading Whisper Model...")
    try:
        from faster_whisper import WhisperModel
        # Using "small" for better accuracy
        MODELS["whisper"] = WhisperModel("small", device="cpu", compute_type="int8")
        logger.info("✅ Whisper Loaded Successfully.")
    except Exception as e:
        logger.error(f"❌ Whisper loading failed: {e}")

# ============================================================================
# AUDIO PROCESSING
# ============================================================================
async def transcribe_audio(audio_bytes: bytes) -> str:
    """Transcribe audio using faster-whisper with VAD"""
    if not MODELS["whisper"]:
        return ""

    loop = asyncio.get_event_loop()

    def _transcribe():
        try:
            # Convert raw PCM to WAV in-memory
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, "wb") as wav_file:
                wav_file.setnchannels(1) # Mono
                wav_file.setsampwidth(2) # 16-bit
                wav_file.setframerate(48000) # 48kHz (LiveKit standard)
                wav_file.writeframes(audio_bytes)
            wav_buffer.seek(0)
            
            # Force Tamil mode for Tunglish (Tamil + English code-switching)
            # This is faster and more accurate for mixed Tamil-English conversations
            segments, info = MODELS["whisper"].transcribe(
                wav_buffer,
                beam_size=5,  # Increased for better accuracy
                language="ta",  # Force Tamil (handles Tamil + English mix better)
                task="translate",  # Translate to English
                vad_filter=True, 
                vad_parameters=dict(min_speech_duration_ms=250, threshold=0.3), # More sensitive to speech
                condition_on_previous_text=False, 
                temperature=0.0,
                no_speech_threshold=0.85,  # Less aggressive silence filtering
                log_prob_threshold=-2.0    # Accept lower confidence audio
            )
            
            logger.info(f"🇮🇳 Tamil mode → Translating to English")
            
            text = " ".join([segment.text for segment in segments]).strip()
            return text
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return ""

    return await loop.run_in_executor(None, _transcribe)

# ============================================================================
# AGENT CLASS
# ============================================================================
class SmartVoiceAgent:
    def __init__(self, room: rtc.Room):
        self.room = room
        self.audio_buffers: Dict[str, bytearray] = {}
        self.silence_counters: Dict[str, float] = {}
        self.is_active = True
        
        # Transcript storage
        self.transcript_storage = TranscriptStorage()
        self.transcript_lines = []
        self.participants = set()
        
        # --- TUNING PARAMETERS ---
        self.voice_threshold = 500      
        self.silence_duration_trigger = 0.8  
        self.min_sentence_duration = 1.0     
        self.max_buffer_duration = 6.0       
        
        # Anti-Hallucination
        self.hallucination_phrases = {
            "thank you", "thanks", "bye", "you", "um", "hmm", "mm-hmm", "uh", "ah"
        }

    async def process_audio_track(self, participant: rtc.RemoteParticipant, track: rtc.AudioTrack):
        pid = participant.identity
        logger.info(f"🎧 Started Smart Listening to: {participant.identity}")
        
        self.audio_buffers[pid] = bytearray()
        self.silence_counters[pid] = 0.0
        
        stream = rtc.AudioStream(track)
        
        try:
            async for event in stream:
                if not self.is_active: break
                
                # Raw PCM 16-bit 48kHz
                frame_data = event.frame.data.tobytes()
                # duration = len(bytes) / (SampleRate * BytesPerSample)
                chunk_duration = len(frame_data) / (48000 * 2) 
                
                # AMPLITUDE DETECTION 
                audio_array = np.frombuffer(frame_data, dtype=np.int16)
                max_vol = np.max(np.abs(audio_array)) if len(audio_array) > 0 else 0
                
                is_speaking = max_vol > self.voice_threshold
                
                if is_speaking:
                    self.silence_counters[pid] = 0.0
                else:
                    self.silence_counters[pid] += chunk_duration
                    
                self.audio_buffers[pid].extend(frame_data)
                
                current_buffer_len = len(self.audio_buffers[pid]) / (48000 * 2)
                
                # DECISION LOGIC
                should_process = False
                
                if (current_buffer_len > self.min_sentence_duration and 
                    self.silence_counters[pid] > self.silence_duration_trigger):
                    should_process = True
                    
                elif current_buffer_len > self.max_buffer_duration:
                    should_process = True
                    logger.info("Trigger: Max duration reached")

                if should_process:
                    audio_to_send = bytes(self.audio_buffers[pid])
                    self.audio_buffers[pid].clear()
                    self.silence_counters[pid] = 0.0
                    
                    asyncio.create_task(self.transcribe_and_publish(participant, audio_to_send))
                    
        except Exception as e:
            logger.error(f"Stream error: {e}")
        finally:
            if pid in self.audio_buffers: del self.audio_buffers[pid]

    async def transcribe_and_publish(self, participant, audio_data):
        # 1. Transcribe (Whisper)
        text = await transcribe_audio(audio_data)
        
        # Filter Hallucinations
        clean = text.lower().strip(".,!? ")
        if len(clean) < 2: return
        if clean in self.hallucination_phrases:
            logger.info(f"🚫 Ignored Hallucination: '{text}'")
            return
            
        logger.info(f"✅ Heard ({participant.identity}): {text}")

        # Store transcript line
        self.transcript_lines.append({
            "speaker": participant.identity,
            "text": text,
            "timestamp": datetime.now().isoformat()
        })
        self.participants.add(participant.identity)

        # 2. Publish (NO TRANSLATION)
        payload = json.dumps({
            "type": "transcription",
            "participantName": participant.identity,
            "text": text,
            "language": "en"
        })
        await self.room.local_participant.publish_data(
            payload, reliable=True, topic="subtitles"
        )

# ============================================================================
# ENTRYPOINT
# ============================================================================
async def entrypoint(ctx: JobContext):
    logger.info(f"🚀 Connecting to room {ctx.room.name}...")
    load_models()
    
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    logger.info("✅ Connected!")
    
    agent = SmartVoiceAgent(ctx.room)
    
    @ctx.room.on("track_subscribed")
    def on_track_subscribed(track, publication, participant):
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            asyncio.create_task(agent.process_audio_track(participant, track))
    
    @ctx.room.on("disconnected")
    def on_disconnected():
        """Handle room disconnection and send transcript via webhook"""
        try:
            logger.info(f"🔌 Room disconnected event triggered for: {ctx.room.name}")
            
            # Save transcript when room closes
            if agent.transcript_lines:
                logger.info(f"💾 Preparing transcript for room: {ctx.room.name}")
                
                # OPTIONAL: Save local backup for debugging
                try:
                    saved_path = agent.transcript_storage.save_transcript(
                        room_name=ctx.room.name,
                        transcript_lines=agent.transcript_lines,
                        participants=list(agent.participants)
                    )
                    logger.info(f"📁 Local backup saved: {saved_path}")
                except Exception as e:
                    logger.warning(f"⚠️ Failed to save local backup: {e}")
                
                # --- SEND TRANSCRIPT DATA VIA WEBHOOK (BEST PRACTICE) ---
                try:
                    import requests
                    from requests.adapters import HTTPAdapter
                    from urllib3.util.retry import Retry
                    
                    api_url = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000")
                    webhook_url = f"{api_url}/api/v1/webhooks/process-transcript"
                    
                    logger.info(f"🔔 Sending transcript data to: {webhook_url}")
                    
                    # Format transcript lines for API
                    formatted_lines = []
                    for line in agent.transcript_lines:
                        formatted_lines.append({
                            "timestamp": line.get("timestamp", ""),
                            "speaker": line.get("speaker", "Unknown"),
                            "text": line.get("text", "")
                        })
                    
                    # Fetch participant emails from Next.js API
                    participant_emails = []
                    try:
                        nextjs_url = os.getenv("NEXTJS_API_URL", "http://localhost:3000")
                        email_api_url = f"{nextjs_url}/api/participant-emails?roomName={ctx.room.name}"
                        logger.info(f"📧 Fetching emails from: {email_api_url}")
                        
                        email_response = requests.get(email_api_url, timeout=5)
                        if email_response.status_code == 200:
                            response_data = email_response.json()
                            # Handle both formats: ["email1", "email2"] or {"emails": ["email1", "email2"]}
                            if isinstance(response_data, dict) and 'emails' in response_data:
                                participant_emails = response_data['emails']
                            elif isinstance(response_data, list):
                                participant_emails = response_data
                            logger.info(f"✅ Retrieved {len(participant_emails)} emails: {participant_emails}")
                        else:
                            logger.warning(f"⚠️ Failed to fetch emails: {email_response.status_code}")
                    except Exception as e:
                        logger.warning(f"⚠️ Could not fetch participant emails: {e}")
                    
                    payload = {
                        "room_name": ctx.room.name,
                        "participants": [{"identity": p, "name": p} for p in agent.participants],
                        "participant_emails": participant_emails,
                        "transcript_lines": formatted_lines,
                        "ended_at": datetime.now().isoformat(),
                        "duration": len(formatted_lines) * 6  # Rough estimate
                    }
                    
                    # Send with retry logic
                    session = requests.Session()
                    retry = Retry(connect=3, backoff_factor=0.5)
                    adapter = HTTPAdapter(max_retries=retry)
                    session.mount('http://', adapter)
                    session.mount('https://', adapter)
                    
                    response = session.post(webhook_url, json=payload, timeout=10)
                    if response.status_code == 200:
                        result = response.json()
                        logger.info(f"✅ Transcript sent successfully: {result.get('message', 'Processing started')}")
                    else:
                        logger.error(f"❌ Webhook failed: {response.status_code} - {response.text}")
                        
                except Exception as e:
                    logger.error(f"❌ Failed to send transcript: {e}", exc_info=True)
            else:
                logger.warning(f"⚠️ No transcript lines to save for room: {ctx.room.name}")
                
        except Exception as e:
            logger.error(f"❌ Critical error in on_disconnected: {e}", exc_info=True)


    # Check for existing tracks
    for p in ctx.room.remote_participants.values():
        for pub in p.track_publications.values():
            if pub.kind == rtc.TrackKind.KIND_AUDIO and pub.track:
                 asyncio.create_task(agent.process_audio_track(p, pub.track))
            elif pub.kind == rtc.TrackKind.KIND_AUDIO:
                pub.set_subscribed(True)

if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            ws_url="ws://127.0.0.1:7880",
            api_key="devkey",
            api_secret="secretsecretsecretsecretsecretsecret1234"
        )
    )