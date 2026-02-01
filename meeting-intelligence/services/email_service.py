from email.message import EmailMessage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
import ssl
from typing import Optional, List
from config.settings import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class EmailService:
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD if settings.SMTP_PASSWORD else None
        self.from_name = "Pi One Intelligence"
        
    def is_configured(self) -> bool:
        """Check if email service is properly configured"""
        return bool(self.smtp_user and self.smtp_password)

    def send_report(
        self, 
        to_email: str, 
        meeting_id: str, 
        share_token: str, 
        summary: str,
        meeting_title: str = None,
        action_count: int = 0,
        decision_count: int = 0
    ) -> bool:
        """Send meeting report email with rich HTML template"""
        
        if not self.is_configured():
            logger.warning("⚠️ SMTP not configured. Skipping email.")
            return False

        if not to_email or '@' not in to_email:
            logger.warning(f"⚠️ Invalid email address: {to_email}")
            return False

        try:
            msg = MIMEMultipart('alternative')
            msg['From'] = f"{self.from_name} <{self.smtp_user}>"
            msg['To'] = to_email
            msg['Subject'] = f"📊 Meeting Report Ready: {meeting_title or meeting_id[:8]}"
            
            base_url = getattr(settings, 'FRONTEND_URL', 'http://localhost:5174')
            link = f"{base_url}/meeting/{meeting_id}?token={share_token}"
            
            # Plain text version
            text_content = f"""
Pi One Intelligence - Meeting Report

Your meeting analysis is ready!

Summary:
{summary[:500]}

View Full Report: {link}

Statistics:
- Action Items: {action_count}
- Decisions: {decision_count}

This link expires in 7 days.

---
Pi One Intelligence
Privacy First. AI Analytics. Instant Insights.
            """
            
            # Rich HTML version
            html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f8fafc;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <!-- Header -->
        <div style="background: linear-gradient(135deg, #6366f1 0%, #818cf8 100%); padding: 30px; border-radius: 16px 16px 0 0; text-align: center;">
            <h1 style="margin: 0; color: white; font-size: 28px; font-weight: 600;">
                📊 Pi One Intelligence
            </h1>
            <p style="margin: 10px 0 0; color: rgba(255,255,255,0.9); font-size: 14px;">
                Your meeting analysis is ready
            </p>
        </div>
        
        <!-- Content -->
        <div style="background: white; padding: 30px; border: 1px solid #e2e8f0; border-top: none;">
            <!-- Meeting Title -->
            <h2 style="margin: 0 0 20px; color: #1e293b; font-size: 20px;">
                {meeting_title or "Meeting Report"}
            </h2>
            
            <!-- Stats -->
            <div style="display: flex; gap: 20px; margin-bottom: 25px;">
                <div style="flex: 1; background: #f1f5f9; padding: 15px; border-radius: 10px; text-align: center;">
                    <div style="font-size: 24px; font-weight: 700; color: #6366f1;">{action_count}</div>
                    <div style="font-size: 12px; color: #64748b; text-transform: uppercase;">Action Items</div>
                </div>
                <div style="flex: 1; background: #f1f5f9; padding: 15px; border-radius: 10px; text-align: center;">
                    <div style="font-size: 24px; font-weight: 700; color: #10b981;">{decision_count}</div>
                    <div style="font-size: 12px; color: #64748b; text-transform: uppercase;">Decisions</div>
                </div>
            </div>
            
            <!-- Summary -->
            <div style="background: #f8fafc; padding: 20px; border-radius: 10px; border-left: 4px solid #6366f1; margin-bottom: 25px;">
                <h3 style="margin: 0 0 10px; color: #475569; font-size: 14px; text-transform: uppercase;">
                    Executive Summary
                </h3>
                <p style="margin: 0; color: #334155; line-height: 1.6; font-size: 14px;">
                    {summary[:500]}{'...' if len(summary) > 500 else ''}
                </p>
            </div>
            
            <!-- CTA Button -->
            <div style="text-align: center; margin: 30px 0;">
                <a href="{link}" style="display: inline-block; background: linear-gradient(135deg, #6366f1 0%, #818cf8 100%); color: white; text-decoration: none; padding: 14px 32px; border-radius: 8px; font-weight: 600; font-size: 16px;">
                    View Full Report →
                </a>
            </div>
            
            <!-- Expiry Notice -->
            <p style="text-align: center; color: #94a3b8; font-size: 12px; margin: 20px 0 0;">
                🔒 This secure link expires in 7 days
            </p>
        </div>
        
        <!-- Footer -->
        <div style="padding: 20px; text-align: center; border-radius: 0 0 16px 16px; background: #f1f5f9;">
            <p style="margin: 0; color: #64748b; font-size: 12px;">
                Privacy First. AI Analytics. Instant Insights.
            </p>
            <p style="margin: 10px 0 0; color: #94a3b8; font-size: 11px;">
                Pi One Intelligence © 2026
            </p>
        </div>
    </div>
</body>
</html>
            """
            
            # Attach both versions
            msg.attach(MIMEText(text_content, 'plain'))
            msg.attach(MIMEText(html_content, 'html'))

            # Send email with SSL/TLS
            context = ssl.create_default_context()
            
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"📧 Email sent successfully to {to_email}")
            return True

        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"❌ SMTP authentication failed: {e}")
            return False
        except smtplib.SMTPRecipientsRefused as e:
            logger.error(f"❌ Recipient refused: {e}")
            return False
        except smtplib.SMTPException as e:
            logger.error(f"❌ SMTP error: {e}")
            return False
        except Exception as e:
            logger.error(f"❌ Failed to send email: {e}")
            return False

    def send_batch_reports(
        self, 
        emails: List[str], 
        meeting_id: str, 
        share_token: str, 
        summary: str,
        **kwargs
    ) -> dict:
        """Send report to multiple recipients"""
        results = {"success": [], "failed": []}
        
        for email in emails:
            if not email:
                continue
            try:
                if self.send_report(email, meeting_id, share_token, summary, **kwargs):
                    results["success"].append(email)
                else:
                    results["failed"].append(email)
            except Exception as e:
                logger.error(f"Failed to send to {email}: {e}")
                results["failed"].append(email)
        
        return results

    def test_connection(self) -> bool:
        """Test SMTP connection"""
        if not self.is_configured():
            return False
        
        try:
            context = ssl.create_default_context()
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.smtp_user, self.smtp_password)
                server.noop()
            return True
        except Exception as e:
            logger.error(f"SMTP connection test failed: {e}")
            return False
