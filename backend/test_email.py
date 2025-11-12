#!/usr/bin/env python3
"""
Test script for email functionality
"""

from routes.email_service import EmailService
import os

def test_email_service():
    print("🧪 Testing Email Service...")
    print("=" * 50)
    
    # Initialize email service
    email_service = EmailService()
    
    # Check configuration
    print(f"📧 Email Address: {email_service.email_address}")
    print(f"🌐 SMTP Host: {email_service.smtp_host}")
    print(f"🔌 SMTP Port: {email_service.smtp_port}")
    print()
    
    # Test email template generation
    print("📝 Testing email templates...")
    
    # Test confirmation email template
    rounds = [
        {"name": "Aptitude", "date": "2025-11-12T00:00:00+00:00"},
        {"name": "Technical", "date": "2025-11-13T00:00:00+00:00"},
        {"name": "HR", "date": "2025-11-14T00:00:00+00:00"}
    ]
    
    subject, body = email_service.get_application_confirmation_template(
        "John Doe", "TCS", "Software Engineer", rounds
    )
    
    print("✅ Confirmation Email Template:")
    print(f"Subject: {subject}")
    print(f"Body Preview: {body[:100]}...")
    print()
    
    # Test status update template
    subject, body = email_service.get_status_update_template(
        "John Doe", "TCS", "Software Engineer", "selected"
    )
    
    print("✅ Status Update Email Template:")
    print(f"Subject: {subject}")
    print(f"Body Preview: {body[:100]}...")
    print()
    
    # Test CSV processing (if file exists)
    csv_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "applications.csv")
    if os.path.exists(csv_file):
        print(f"📄 CSV file found: {csv_file}")
        print("Note: Use the web interface or API endpoints to test actual email sending")
    else:
        print("⚠️ CSV file not found. Create some applications first.")
    
    print()
    print("🎉 Email service test completed!")
    print("💡 To test actual email sending:")
    print("   1. Start the Flask server: python app.py")
    print("   2. Use the Email Manager in the web interface")
    print("   3. Or use the API endpoints directly")

if __name__ == "__main__":
    test_email_service()