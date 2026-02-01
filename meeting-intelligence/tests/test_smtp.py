import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

print("=" * 80)
print("TESTING SMTP EMAIL CONFIGURATION")
print("=" * 80)

smtp_host = "smtp.gmail.com"
smtp_port = 587
smtp_user = "dharan.v2006@gmail.com"
smtp_password = "mungzcgadtzzjysa"

print(f"\n📧 SMTP Settings:")
print(f"   Host: {smtp_host}")
print(f"   Port: {smtp_port}")
print(f"   User: {smtp_user}")
print(f"   Password: {'*' * len(smtp_password)}")

# Create test email
msg = MIMEMultipart()
msg['From'] = smtp_user
msg['To'] = smtp_user  # Send to yourself for testing
msg['Subject'] = "✅ Test Email from Meeting Intelligence System"

body = """
Hello!

This is a test email from your Meeting Intelligence system.

If you're reading this, it means:
✅ SMTP configuration is correct
✅ Gmail app password is working
✅ Email service is functional

Next steps:
1. Join a meeting with your email address
2. Leave the meeting
3. Check your inbox for the meeting report

Best regards,
Meeting Intelligence System
"""

msg.attach(MIMEText(body, 'plain'))

print(f"\n📨 Sending test email to: {smtp_user}")
print("   Please wait...")

try:
    # Connect to SMTP server
    print("\n🔌 Connecting to SMTP server...")
    server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
    
    print("🔐 Starting TLS encryption...")
    server.starttls()
    
    print("🔑 Logging in...")
    server.login(smtp_user, smtp_password)
    
    print("📤 Sending email...")
    server.send_message(msg)
    
    print("👋 Closing connection...")
    server.quit()
    
    print("\n" + "=" * 80)
    print("✅ SUCCESS! Email sent successfully!")
    print("=" * 80)
    print(f"\n📬 Check your inbox: {smtp_user}")
    print("   (Don't forget to check spam folder)")
    
except smtplib.SMTPAuthenticationError as e:
    print("\n" + "=" * 80)
    print("❌ AUTHENTICATION FAILED!")
    print("=" * 80)
    print("\nPossible reasons:")
    print("1. App password is incorrect")
    print("2. 2-Step Verification not enabled on Google Account")
    print("3. App password was revoked")
    print(f"\nError: {e}")
    
except smtplib.SMTPException as e:
    print("\n" + "=" * 80)
    print("❌ SMTP ERROR!")
    print("=" * 80)
    print(f"\nError: {e}")
    
except Exception as e:
    print("\n" + "=" * 80)
    print("❌ UNEXPECTED ERROR!")
    print("=" * 80)
    print(f"\nError: {e}")
    print("\nPlease check:")
    print("1. Internet connection")
    print("2. Firewall settings")
    print("3. SMTP credentials")
