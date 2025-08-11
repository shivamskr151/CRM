#!/usr/bin/env python3
"""
Setup Default Outgoing Email Account Script

This script sets up the default outgoing email account with the provided SMTP settings:
- SMTP Server: smtpout.secureserver.net
- Port: 465
- Domain: variphi.com
- Username: information@variphi.com
- Password: Nextneural@2402
- SSL: Enabled
- Authentication: Login
- STARTTLS Auto: Disabled
- OpenSSL Verify Mode: None
"""

import frappe
import os
import sys

def setup_email_account():
    """Setup the default outgoing email account with the provided SMTP settings"""
    print("🔧 Setting up Default Outgoing Email Account...")
    
    try:
        # Email account configuration with exact settings provided
        email_settings = {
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
        }
        
        # Check if email account already exists
        existing_account = frappe.db.exists("Email Account", {"email_id": "information@variphi.com"})
        
        if existing_account:
            print(f"   📧 Email account already exists: {existing_account}")
            email_account = frappe.get_doc("Email Account", existing_account)
            
            # Update with latest settings
            email_account.update(email_settings)
            email_account.save()
            print("   ✅ Email account updated successfully")
        else:
            print("   📧 Creating new email account...")
            email_account = frappe.get_doc(email_settings)
            email_account.insert()
            print("   ✅ Email account created successfully")
        
        # Ensure it's set as default outgoing
        if not email_account.default_outgoing:
            email_account.default_outgoing = 1
            email_account.save()
            print("   ✅ Set as default outgoing email account")
        
        # Clear any other default outgoing accounts
        other_defaults = frappe.get_all("Email Account", 
            filters={"default_outgoing": 1, "name": ["!=", email_account.name]})
        
        for other_account in other_defaults:
            frappe.db.set_value("Email Account", other_account.name, "default_outgoing", 0)
            print(f"   🔄 Removed default outgoing from: {other_account.name}")
        
        # Clear cache to ensure changes take effect
        frappe.clear_cache()
        
        print("✅ Email account setup completed successfully!")
        
        # Display current configuration
        print("\n📋 Current Email Account Configuration:")
        print(f"   Account Name: {email_account.email_account_name}")
        print(f"   Email ID: {email_account.email_id}")
        print(f"   SMTP Server: {email_account.smtp_server}")
        print(f"   SMTP Port: {email_account.smtp_port}")
        print(f"   SSL Enabled: {email_account.use_ssl_for_outgoing}")
        print(f"   Default Outgoing: {email_account.default_outgoing}")
        print(f"   Authentication: {email_account.authentication}")
        
        # Test email sending
        print("\n📧 Testing email sending...")
        try:
            frappe.sendmail(
                recipients="information@variphi.com",
                subject="Test Email from Variphi CRM",
                message="This is a test email to verify the email configuration is working correctly.",
                now=True
            )
            print("✅ Test email sent successfully!")
        except Exception as e:
            print(f"❌ Test email failed: {str(e)}")
            print("   This might be normal if the email server requires additional configuration.")
        
        return True
        
    except Exception as e:
        print(f"❌ Error setting up email account: {str(e)}")
        frappe.log_error(f"Email account setup failed: {str(e)}", "Email Setup Error")
        return False

def main():
    """Main function to run the email account setup"""
    print("🚀 Starting Email Account Setup...")
    
    try:
        # Initialize Frappe
        if not frappe.db:
            print("❌ Frappe database connection not available")
            return False
        
        # Run the setup
        success = setup_email_account()
        
        if success:
            print("\n🎉 Email account setup completed successfully!")
            print("   You can now use the CRM to send emails through the configured account.")
        else:
            print("\n❌ Email account setup failed!")
            return False
            
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        return False

if __name__ == "__main__":
    main()
