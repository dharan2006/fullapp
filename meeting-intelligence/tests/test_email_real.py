from services.email_service import EmailService
import uuid

def test_email():
    print("Testing Email Service with Real Credentials...")
    service = EmailService()
    
    success = service.send_report(
        to_email="dharan.v2006@gmail.com", 
        meeting_id=str(uuid.uuid4()), 
        share_token="test-token-123",
        summary="This is a test summary from the automated system."
    )
    
    if success:
        print("\n✅ Email sent successfully! Check your inbox.")
    else:
        print("\n❌ Email failed. Check logs.")

if __name__ == "__main__":
    test_email()
