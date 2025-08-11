#!/usr/bin/env python3
"""
Comprehensive Email Fix Script

This script applies the exact SMTP configuration provided and tests the invitation email functionality.
"""

import os
import sys
import frappe
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def setup_frappe():
    """Setup Frappe environment"""
    try:
        # Add the current directory to Python path
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        # Initialize Frappe
        frappe.init(site='site1.localhost')
        frappe.connect()
        
        print("✅ Frappe environment initialized")
        return True
    except Exception as e:
        print(f"❌ Failed to initialize Frappe: {str(e)}")
        return False

def test_smtp_directly():
    """Test SMTP connection directly with the provided settings"""
    print("\n🧪 Testing SMTP Connection Directly...")
    
    # SMTP Configuration from user
    smtp_server = "smtpout.secureserver.net"
    smtp_port = 465
    username = "information@variphi.com"
    password = "Nextneural@2402"
    
    try:
        # Create SSL context
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        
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
        msg['Subject'] = "SMTP Configuration Test - Variphi CRM"
        msg.attach(MIMEText("This is a test email to verify SMTP configuration for Variphi CRM.", 'plain'))
        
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

def configure_email_account():
    """Configure email account with the exact settings provided"""
    print("\n🔧 Configuring Email Account...")
    
    try:
        # Check if email account already exists
        existing_account = frappe.db.exists("Email Account", {"email_id": "information@variphi.com"})
        
        if existing_account:
            print(f"   Email account already exists: {existing_account}")
            email_account = frappe.get_doc("Email Account", existing_account)
        else:
            print("   Creating new email account...")
            email_account = frappe.get_doc({
                "doctype": "Email Account",
                "email_account_name": "Variphi CRM",
                "name": "Variphi CRM",
                "email_id": "information@variphi.com",
                "service": "Custom",
                "enable_incoming": 0,
                "enable_outgoing": 1,
                "default_incoming": 0,
                "default_outgoing": 1,
                "email_sync_option": "ALL",
                "initial_sync_count": 100,
                "create_contact": 1,
                "track_email_status": 1,
                "use_tls": 0,
                "use_imap": 0,
                "smtp_port": 465,
                "smtp_server": "smtpout.secureserver.net",
                "login": "information@variphi.com",
                "password": "Nextneural@2402",
                "use_ssl_for_outgoing": 1,
                "always_use_account_email_id_as_sender": 1,
                "no_smtp_authentication": 0,
                "append_to": "CRM Lead",
                "domain": "variphi.com",
                "signature": "",
                "enable_auto_reply": 0,
                "auto_email_id": "information@variphi.com",
                "awaiting_password": 0,
                "ascii_encode_password": 0,
                "login_id_is_different": 0,
                "login_id": "information@variphi.com",
                "validate_ssl_certificate": 0,
                "use_starttls": 0,
                "email_server": None,
                "incoming_port": 0,
                "authentication": "login",
                "enable_starttls_auto": 0,
                "openssl_verify_mode": "none"
            })
            email_account.insert()
        
        # Update with latest settings
        email_account.update({
            "smtp_server": "smtpout.secureserver.net",
            "smtp_port": 465,
            "login": "information@variphi.com",
            "password": "Nextneural@2402",
            "use_ssl_for_outgoing": 1,
            "use_tls": 0,
            "validate_ssl_certificate": 0,
            "use_starttls": 0,
            "authentication": "login",
            "enable_starttls_auto": 0,
            "openssl_verify_mode": "none",
            "default_outgoing": 1
        })
        
        email_account.save()
        
        # Set as default outgoing email account
        frappe.db.set_value("Email Account", email_account.name, "default_outgoing", 1)
        
        # Clear cache
        frappe.clear_cache()
        
        print("✅ Email account configured successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error configuring email account: {str(e)}")
        return False

def test_frappe_email():
    """Test email sending through Frappe"""
    print("\n📧 Testing Frappe Email Sending...")
    
    try:
        # Test sending email through Frappe
        frappe.sendmail(
            recipients="information@variphi.com",
            subject="Test Email from Frappe CRM",
            message="This is a test email sent through Frappe to verify the email configuration.",
            now=True
        )
        
        print("✅ Frappe email sending successful!")
        return True
        
    except Exception as e:
        print(f"❌ Frappe email sending failed: {str(e)}")
        return False

def test_invitation_email():
    """Test invitation email functionality"""
    print("\n🎯 Testing Invitation Email...")
    
    try:
        # Create a test invitation
        test_email = "test@example.com"
        test_role = "Sales User"
        
        # Check if invitation already exists
        existing_invitation = frappe.db.exists("CRM Invitation", {"email": test_email})
        if existing_invitation:
            invitation = frappe.get_doc("CRM Invitation", existing_invitation)
            print(f"   Using existing test invitation: {invitation.name}")
        else:
            invitation = frappe.get_doc({
                "doctype": "CRM Invitation",
                "email": test_email,
                "role": test_role
            })
            invitation.insert(ignore_permissions=True)
            print(f"   Created new test invitation: {invitation.name}")
        
        # Check if email was sent
        if invitation.email_sent_at:
            print(f"   Email sent at: {invitation.email_sent_at}")
            return True
        else:
            print("   Email not sent automatically, trying manual send...")
            # Try manual email sending
            email_sent = invitation.invite_via_email()
            if email_sent:
                print("   Manual email sending successful")
                return True
            else:
                print("   Manual email sending failed")
                return False
        
    except Exception as e:
        print(f"❌ Error testing invitation email: {str(e)}")
        return False

def check_email_status():
    """Check email configuration status"""
    print("\n📊 Email Configuration Status...")
    
    try:
        # Check default email accounts
        email_accounts = frappe.get_all("Email Account", filters={"default_outgoing": 1})
        print(f"   Default outgoing email accounts: {len(email_accounts)}")
        
        for account in email_accounts:
            email_account = frappe.get_doc("Email Account", account.name)
            print(f"   - {email_account.email_account_name}: {email_account.email_id}")
            print(f"     SMTP: {email_account.smtp_server}:{email_account.smtp_port}")
            print(f"     SSL: {email_account.use_ssl_for_outgoing}")
            print(f"     TLS: {email_account.use_tls}")
        
        # Check email queue
        email_queue = frappe.get_all("Email Queue", fields=["name", "status"])
        print(f"   Email queue items: {len(email_queue)}")
        
        failed_emails = [e for e in email_queue if e.status == "Failed"]
        if failed_emails:
            print(f"   Failed emails: {len(failed_emails)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking email status: {str(e)}")
        return False

def main():
    """Main function to run the comprehensive email fix"""
    print("🚀 Starting Comprehensive Email Fix...")
    print("=" * 50)
    
    # Setup Frappe
    if not setup_frappe():
        return
    
    # Test SMTP directly
    smtp_success = test_smtp_directly()
    
    # Configure email account
    config_success = configure_email_account()
    
    # Test Frappe email
    frappe_success = test_frappe_email()
    
    # Test invitation email
    invitation_success = test_invitation_email()
    
    # Check status
    status_success = check_email_status()
    
    print("\n" + "=" * 50)
    print("📋 SUMMARY")
    print("=" * 50)
    print(f"SMTP Direct Test: {'✅ PASS' if smtp_success else '❌ FAIL'}")
    print(f"Email Account Config: {'✅ PASS' if config_success else '❌ FAIL'}")
    print(f"Frappe Email Test: {'✅ PASS' if frappe_success else '❌ FAIL'}")
    print(f"Invitation Email Test: {'✅ PASS' if invitation_success else '❌ FAIL'}")
    print(f"Status Check: {'✅ PASS' if status_success else '❌ FAIL'}")
    
    if all([smtp_success, config_success, frappe_success, invitation_success, status_success]):
        print("\n🎉 All tests passed! Email configuration is working correctly.")
        print("You can now invite users and they will receive invitation emails.")
    else:
        print("\n⚠️  Some tests failed. Please check the error messages above.")
    
    # Cleanup
    frappe.destroy()

if __name__ == "__main__":
    main()
