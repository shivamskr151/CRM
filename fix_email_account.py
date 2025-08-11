#!/usr/bin/env python3
"""
Fix script for Email Account configuration issue
This script fixes the 'NoneType' object has no attribute 'encode' error
"""

import frappe

def fix_email_account():
    """
    Fix the email account configuration to prevent the encode error
    """
    try:
        # Initialize Frappe
        frappe.init(site="crm.localhost")
        frappe.connect()
        
        print("🔧 Fixing email account configuration...")
        
        # Get all email accounts
        email_accounts = frappe.get_all("Email Account", filters={"default_outgoing": 1})
        
        if not email_accounts:
            print("❌ No default outgoing email account found")
            return False
        
        for account in email_accounts:
            email_doc = frappe.get_doc("Email Account", account.name)
            print(f"📧 Checking email account: {email_doc.name}")
            print(f"   Email ID: {email_doc.email_id}")
            print(f"   Name field: {email_doc.name}")
            
            # Fix the name field if it's None or empty
            if not email_doc.name or email_doc.name == "None":
                email_doc.name = "Variphi CRM"
                email_doc.save()
                print(f"   ✅ Fixed name field to: {email_doc.name}")
            else:
                print(f"   ✅ Name field is already set: {email_doc.name}")
        
        # Also ensure we have a proper email account with all required fields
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
        }
        
        # Check if email account already exists
        existing_account = frappe.db.exists("Email Account", {"email_id": "information@variphi.com"})
        
        if existing_account:
            # Update existing email account
            email_account = frappe.get_doc("Email Account", existing_account)
            email_account.update(email_settings)
            email_account.name = "Variphi CRM"
            email_account.save()
            print("✅ Email account updated successfully")
        else:
            # Create new email account
            email_account = frappe.get_doc({
                "doctype": "Email Account",
                **email_settings
            })
            email_account.insert()
            print("✅ Email account created successfully")
        
        # Set as default outgoing email account
        frappe.db.set_value("Email Account", email_account.name, "default_outgoing", 1)
        
        # Clear cache to ensure changes take effect
        frappe.clear_cache()
        
        print("✅ Email account configuration fixed successfully")
        return True
        
    except Exception as e:
        print(f"❌ Error fixing email account: {str(e)}")
        return False
    finally:
        frappe.destroy()

if __name__ == "__main__":
    print("Applying email account fix...")
    success = fix_email_account()
    if success:
        print("✅ Email account fix applied successfully")
    else:
        print("❌ Email account fix failed")
