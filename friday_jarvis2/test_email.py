"""
Standalone email test - doesn't import heavy dependencies from tools.py
Tests the email sending functionality directly.
"""
from dotenv import load_dotenv
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import logging

load_dotenv()

def test_send_email():
    """
    Test email sending functionality with specified parameters.
    """
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Test parameters
    to_email = "akram.chefchaouni.2021@gmail.com"
    subject = "test"
    message = "hi from defom"
    
    print("=" * 60)
    print("Testing Email Sending Function")
    print("=" * 60)
    print(f"To: {to_email}")
    print(f"Subject: {subject}")
    print(f"Message: {message}")
    print("=" * 60)
    print()
    
    # Get credentials from environment variables
    gmail_user = os.getenv("GMAIL_USER")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    
    if not gmail_user or not gmail_password:
        print("❌ ERROR: Gmail credentials not found in environment variables!")
        print("Please set GMAIL_USER and GMAIL_APP_PASSWORD in your .env file")
        return False
    
    print(f"Using Gmail account: {gmail_user}")
    print()
    
    try:
        # Gmail SMTP configuration
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        
        print("Connecting to Gmail SMTP server...")
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Attach message body
        msg.attach(MIMEText(message, 'plain'))
        
        # Connect to Gmail SMTP server
        print("Establishing SMTP connection...")
        server = smtplib.SMTP(smtp_server, smtp_port)
        
        print("Starting TLS encryption...")
        server.starttls()  # Enable TLS encryption
        
        print("Authenticating...")
        server.login(gmail_user, gmail_password)
        
        # Send email
        print("Sending email...")
        text = msg.as_string()
        server.sendmail(gmail_user, [to_email], text)
        server.quit()
        
        print()
        print("=" * 60)
        print("✅ SUCCESS!")
        print("=" * 60)
        print(f"Email sent successfully to {to_email}")
        print("=" * 60)
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print()
        print("=" * 60)
        print("❌ AUTHENTICATION ERROR")
        print("=" * 60)
        print("Gmail authentication failed!")
        print("Please check:")
        print("1. GMAIL_USER is correct")
        print("2. GMAIL_APP_PASSWORD is a valid App Password (not your regular password)")
        print("3. 2-Step Verification is enabled on your Google account")
        print()
        print(f"Error details: {str(e)}")
        print("=" * 60)
        return False
        
    except smtplib.SMTPException as e:
        print()
        print("=" * 60)
        print("❌ SMTP ERROR")
        print("=" * 60)
        print(f"SMTP error occurred: {str(e)}")
        print("=" * 60)
        return False
        
    except Exception as e:
        print()
        print("=" * 60)
        print("❌ ERROR")
        print("=" * 60)
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print("=" * 60)
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print()
    print("Email Test Script")
    print("This is a standalone test that doesn't require heavy dependencies")
    print()
    
    success = test_send_email()
    
    print()
    if success:
        print("✅ Test completed successfully!")
        exit(0)
    else:
        print("❌ Test failed!")
        exit(1)
