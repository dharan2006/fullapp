# Agent Configuration
# Change these settings based on your meeting language

# LANGUAGE MODE
# Options: "tamil", "english", "auto"
# - "tamil": Best for Tunglish (Tamil + English mix) - RECOMMENDED
# - "english": English-only meetings (fastest)
# - "auto": Auto-detect language (slowest, less accurate for Tunglish)
LANGUAGE_MODE = "tamil"

# WHISPER MODEL
# Options: "tiny", "base", "small", "medium"
# - "tiny": Fastest, less accurate (good for testing)
# - "base": Fast, decent accuracy
# - "small": Balanced (current) - RECOMMENDED
# - "medium": Slow, best accuracy
WHISPER_MODEL = "small"

# PROCESSING SPEED
# beam_size: Lower = faster, Higher = more accurate
# Options: 1 (fastest), 3 (balanced), 5 (accurate)
BEAM_SIZE = 3

# VOICE DETECTION
# Adjust these if transcription is too slow or too fast
MIN_SPEECH_DURATION_MS = 500  # Minimum speech length to process
SILENCE_DURATION_TRIGGER = 0.8  # Seconds of silence before processing
VAD_THRESHOLD = 0.4  # Voice activity detection sensitivity (0.0-1.0)
