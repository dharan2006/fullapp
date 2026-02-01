
import logging
import asyncio
import time
from faster_whisper import WhisperModel
import ollama

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("test_models")

def test_whisper():
    print("\n--- Testing Whisper (STT) ---")
    try:
        print("Loading Whisper 'tiny.en' model...")
        start = time.time()
        model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
        print(f"Whisper loaded in {time.time() - start:.2f}s used on CPU")
        print("Whisper Status: ✅ SUCCESS")
    except Exception as e:
        print(f"Whisper Status: ❌ FAILED - {e}")

def test_ollama():
    print("\n--- Testing Ollama (Translation) ---")
    try:
        print("Sending request to Ollama (llama3)...")
        start = time.time()
        # Simple translation test
        response = ollama.chat(model='llama3', messages=[
            {'role': 'user', 'content': 'Translate "Hello" to Tamil. Output only the word.'},
        ])
        print(f"Ollama Response: {response['message']['content']}")
        print(f"Ollama took {time.time() - start:.2f}s")
        print("Ollama Status: ✅ SUCCESS")
    except Exception as e:
        print(f"Ollama Status: ❌ FAILED - {e}")
        print("Make sure 'ollama serve' is running!")

if __name__ == "__main__":
    test_whisper()
    test_ollama()
    print("\nTest Complete.")
