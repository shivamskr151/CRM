#!/usr/bin/env python3
"""
Direct SMTP Test Script

This script tests the SMTP configuration directly without requiring Frappe.
Useful for verifying email credentials and server connectivity.
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import sys

def test_smtp_connection():
    """Test SMTP connection to the configured server"""
    print("🧪 Testing SMTP Connection...")
    
    # SMTP Configuration (from the CRM settings)
    smtp_server = "smtpout.secureserver.net"
    smtp_port = 465
    username = "information@variphi.com"
    password = "Nextneural@2402"
    
    try:
        # Create SSL context
        context = ssl.create_default_context()
        
        # Connect to SMTP server
        print(f"   Connecting to {smtp_server}:{smtp_port}...")
        server = smtplib.SMTP_SSL(smtp_server, smtp_port, context=context)
        
        # Login
        print(f"   Logging in with {username}...")
        server.login(username, password)
        
        # Test sending a simple email
        print("   Sending test email...")
        msg = MIMEMultipart()
        msg['From'] = username
        msg['To'] = username  # Send to self for testing
        msg['Subject'] = "SMTP Configuration Test"
        msg.attach(MIMEText("This is a test email to verify SMTP configuration.", 'plain'))
        
        server.send_message(msg)
        server.quit()
        
        print("✅ SMTP connection and email sending successful!")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Authentication failed: {e}")
        return False
    except smtplib.SMTPConnectError as e:
        print(f"❌ Connection failed: {e}")
        return False
    except smtplib.SMTPException as e:
        print(f"❌ SMTP error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def test_invitation_email_simulation():
    """Simulate sending an invitation email"""
    print("\n📧 Simulating Invitation Email...")
    
    # SMTP Configuration
    smtp_server = "smtpout.secureserver.net"
    smtp_port = 465
    username = "information@variphi.com"
    password = "Nextneural@2402"
    
    try:
        # Read email template
        template_path = "crm/templates/emails/crm_invitation.html"
        with open(template_path, 'r') as f:
            template_content = f.read()
        
        # Simulate template variables
        invite_link = "https://example.com/invite/test123"
        role = "Sales User"
        invited_by = "System Administrator"
        
        # Replace template variables
        email_content = template_content.replace('{{ invite_link }}', invite_link)
        email_content = email_content.replace('{{ role }}', role)
        email_content = email_content.replace('{{ invited_by }}', invited_by)
        
        print("   Template processed successfully")
        
        # Create SSL context
        context = ssl.create_default_context()
        
        # Connect to SMTP server
        server = smtplib.SMTP_SSL(smtp_server, smtp_port, context=context)
        server.login(username, password)
        
        # Create email message
        msg = MIMEMultipart('alternative')
        msg['From'] = username
        msg['To'] = username  # Send to self for testing
        msg['Subject'] = f"Invitation to join CRM - {role}"
        
        # Add HTML content
        msg.attach(MIMEText(email_content, 'html'))
        
        # Send email
        server.send_message(msg)
        server.quit()
        
        print("✅ Invitation email simulation successful!")
        return True
        
    except Exception as e:
        print(f"❌ Error in invitation email simulation: {e}")
        return False

def main():
    """Main function to run tests"""
    print("🚀 Direct SMTP Configuration Test")
    print("=" * 40)
    
    # Test basic SMTP connection
    smtp_success = test_smtp_connection()
    
    if smtp_success:
        # Test invitation email simulation
        invitation_success = test_invitation_email_simulation()
        
        if invitation_success:
            print("\n🎉 All tests passed! Email configuration is working correctly.")
            print("📧 The issue might be in the Frappe email system configuration.")
        else:
            print("\n❌ Invitation email simulation failed.")
            print("📧 There might be an issue with the email template or content.")
    else:
        print("\n❌ SMTP connection failed.")
        print("📧 Please check your SMTP server settings and credentials.")
    
    print("\n" + "=" * 40)

if __name__ == "__main__":
    main()
