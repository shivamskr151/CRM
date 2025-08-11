#!/usr/bin/env python3
"""
Apply Email Configuration Script

This script applies the email configuration with the provided SMTP settings.
"""

import frappe

def apply_email_config():
    """Apply the email configuration"""
    print("🔧 Applying Email Configuration...")
    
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
        
        # Test email sending
        print("📧 Testing email sending...")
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
        
        return True
        
    except Exception as e:
        print(f"❌ Error configuring email account: {str(e)}")
        return False

if __name__ == "__main__":
    apply_email_config()
