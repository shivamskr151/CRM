#!/usr/bin/env python3
"""
Email Setup Console Script

This script can be executed through the bench console to set up the email account.
Copy and paste the content of the setup_email() function into the bench console.
"""

def setup_email():
    """Setup the email account - copy this function content to bench console"""
    print("🔧 Setting up Email Account...")
    
    try:
        # Email account configuration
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
            print(f"   Email account already exists: {existing_account}")
            email_account = frappe.get_doc("Email Account", existing_account)
            email_account.update(email_settings)
            email_account.save()
            print("   ✅ Email account updated successfully")
        else:
            print("   Creating new email account...")
            email_account = frappe.get_doc(email_settings)
            email_account.insert()
            print("   ✅ Email account created successfully")
        
        # Set as default outgoing
        email_account.default_outgoing = 1
        email_account.save()
        
        # Clear other default outgoing accounts
        other_defaults = frappe.get_all("Email Account", 
            filters={"default_outgoing": 1, "name": ["!=", email_account.name]})
        
        for other_account in other_defaults:
            frappe.db.set_value("Email Account", other_account.name, "default_outgoing", 0)
        
        # Clear cache
        frappe.clear_cache()
        
        print("✅ Email account setup completed!")
        print(f"   Account: {email_account.email_account_name}")
        print(f"   Email: {email_account.email_id}")
        print(f"   SMTP Server: {email_account.smtp_server}:{email_account.smtp_port}")
        print(f"   Default Outgoing: {email_account.default_outgoing}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

# Console commands to run:
print("""
To set up the email account, run these commands in the bench console:

1. Copy and paste the setup_email() function content
2. Run: setup_email()

Or run this one-liner:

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
    "smtp_port": 465,
    "smtp_server": "smtpout.secureserver.net",
    "login": "information@variphi.com",
    "password": "Nextneural@2402",
    "use_ssl_for_outgoing": 1,
    "domain": "variphi.com",
    "authentication": "login",
    "enable_starttls_auto": 0,
    "openssl_verify_mode": "none"
}

existing_account = frappe.db.exists("Email Account", {"email_id": "information@variphi.com"})
if existing_account:
    email_account = frappe.get_doc("Email Account", existing_account)
    email_account.update(email_settings)
else:
    email_account = frappe.get_doc(email_settings)
    email_account.insert()

email_account.default_outgoing = 1
email_account.save()
frappe.clear_cache()
print("Email account configured successfully!")
""")
