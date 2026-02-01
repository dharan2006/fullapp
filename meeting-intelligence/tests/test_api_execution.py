import requests
import os
import time

def test_api_submit():
    # Configuration
    API_URL = "http://localhost:8000/api/v1/meetings/analyze"
    TEST_FILE = "tests/dummy_transcript.txt"
    EMAIL = "dharan.v2006@gmail.com"  # The recipient email
    
    EMAIL = "dharan.v2006@gmail.com"  # The recipient email
    
    # Create a dummy file
    with open(TEST_FILE, "w") as f:
        f.write("[10:00:00] Alice: This is a test meeting for API verification.\n")
        f.write("[10:00:10] Bob: We are testing the fire and forget mechanism.\n")
        f.write("[10:00:20] Alice: Action item: Check if email is received.\n")
        f.write("[10:00:30] Bob: Decision: The test is successful.\n")

    print(f"🚀 Submitting '{TEST_FILE}' to {API_URL}")
    print(f"📧 Recipient: {EMAIL}")

    try:
        with open(TEST_FILE, "rb") as f:
            files = {"file": (os.path.basename(TEST_FILE), f, "text/plain")}
            params = {"email": EMAIL}
            
            start_time = time.time()
            response = requests.post(API_URL, files=files, params=params)
            duration = time.time() - start_time
            
        if response.status_code == 200:
            data = response.json()
            print("\n✅ Success! Request accepted.")
            print(f"⏱️ Response Time: {duration:.2f} seconds (Should be fast - 'Fire and Forget')")
            print("------------------------------------------------")
            print(f"RAW RESPONSE: {response.text}")
            print(f"Status:  {data.get('status')}")
            print(f"Message: {data.get('message')}")
            print(f"Recipient: {data.get('recipient')}")
            print("------------------------------------------------")
            print("Now check the backend logs or your email inbox for the result!")
        else:
            print(f"\n❌ Failed: {response.status_code}")
            print(response.text)

    except Exception as e:
        print(f"\n❌ Script Error: {e}")

if __name__ == "__main__":
    test_api_submit()
