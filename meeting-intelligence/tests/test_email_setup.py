import os
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.email_service import EmailService
from config.settings import settings

def test_email():
    print("📧 Testing Email Service Setup...")
    
    # Check Settings
    print(f"   host: {settings.SMTP_HOST}")
    print(f"   port: {settings.SMTP_PORT}")
    print(f"   user: {settings.SMTP_USER}")
    print(f"   pass: {'******' if settings.SMTP_PASSWORD else 'NOT SET'}")

    recipient = input("\n👥 Enter recipient email to test (or press Enter to skip): ")
    if not recipient:
        print("Skipping send test.")
        return

    email_service = EmailService()
    
    print(f"\n🚀 Sending test email to {recipient}...")
    success = email_service.send_report(
        to_email=recipient,
        meeting_id="TEST-MEETING-123",
        share_token="test-token-xyz",
        summary="This is a test summary from the Meeting Intelligence verification script."
    )
    
    if success:
        print("✅ Email sent successfully! Check your inbox.")
    else:
        print("❌ Email failed to send. Check logs/console above.")

if __name__ == "__main__":
    test_email()
