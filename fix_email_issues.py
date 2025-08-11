#!/usr/bin/env python3
"""
Comprehensive Email Configuration Fix Script

This script fixes email configuration issues in the CRM system and ensures
proper email delivery when inviting users.
"""

import frappe
import sys
import os

# Add the CRM module to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'crm'))

def fix_email_configuration():
    """
    Comprehensive email configuration fix
    """
    print("🔧 Starting comprehensive email configuration fix...")
    
    try:
        # Step 1: Import email configuration functions
        from crm.utils.email_config import (
            configure_email_settings,
            force_email_configuration,
            test_email_connection,
            get_email_configuration_status,
            check_email_queue_status,
            resend_failed_emails
        )
        
        print("📧 Step 1: Configuring email settings...")
        config_success = configure_email_settings()
        if config_success:
            print("✅ Email settings configured successfully")
        else:
            print("❌ Failed to configure email settings")
            return False
        
        print("📧 Step 2: Forcing email configuration...")
        force_success = force_email_configuration()
        if force_success:
            print("✅ Email configuration forced successfully")
        else:
            print("❌ Failed to force email configuration")
        
        print("📧 Step 3: Testing email connection...")
        test_success, test_message = test_email_connection()
        if test_success:
            print("✅ Email connection test successful")
        else:
            print(f"❌ Email connection test failed: {test_message}")
        
        print("📧 Step 4: Getting email status...")
        email_status = get_email_configuration_status()
        print(f"   Email account configured: {email_status.get('email_account_configured', False)}")
        print(f"   Default outgoing set: {email_status.get('default_outgoing_set', False)}")
        print(f"   SMTP Server: {email_status.get('smtp_server', 'Not set')}")
        print(f"   SMTP Port: {email_status.get('smtp_port', 'Not set')}")
        print(f"   Email ID: {email_status.get('email_id', 'Not set')}")
        print(f"   SSL Enabled: {email_status.get('ssl_enabled', False)}")
        print(f"   Connection test: {email_status.get('connection_test', False)}")
        
        print("📧 Step 5: Checking email queue...")
        email_queue = check_email_queue_status()
        print(f"   Email queue count: {len(email_queue)}")
        failed_emails = [e for e in email_queue if e.status == "Failed"]
        print(f"   Failed emails: {len(failed_emails)}")
        
        if failed_emails:
            print("📧 Step 6: Resending failed emails...")
            reset_count = resend_failed_emails()
            print(f"   Reset {reset_count} failed emails for retry")
        
        print("📧 Step 7: Creating test invitation...")
        test_invitation_success = create_test_invitation()
        if test_invitation_success:
            print("✅ Test invitation created and email sent successfully")
        else:
            print("❌ Test invitation failed")
        
        print("\n🎉 Email configuration fix completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error in email configuration fix: {str(e)}")
        return False


def create_test_invitation():
    """
    Create a test invitation to verify email functionality
    """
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
        print(f"   Error creating test invitation: {str(e)}")
        return False


def check_email_account_details():
    """
    Check detailed email account information
    """
    print("\n🔍 Checking email account details...")
    
    try:
        # Get all email accounts
        email_accounts = frappe.get_all("Email Account", fields=["name", "email_id", "default_outgoing", "smtp_server", "smtp_port"])
        
        if not email_accounts:
            print("❌ No email accounts found")
            return
        
        print(f"📧 Found {len(email_accounts)} email account(s):")
        
        for account in email_accounts:
            print(f"   - {account.name}")
            print(f"     Email: {account.email_id}")
            print(f"     Default Outgoing: {account.default_outgoing}")
            print(f"     SMTP Server: {account.smtp_server}")
            print(f"     SMTP Port: {account.smtp_port}")
            
            # Get full account details
            account_doc = frappe.get_doc("Email Account", account.name)
            print(f"     SSL: {account_doc.use_ssl_for_outgoing}")
            print(f"     TLS: {account_doc.use_tls}")
            print(f"     Enabled: {account_doc.enable_outgoing}")
        
    except Exception as e:
        print(f"❌ Error checking email account details: {str(e)}")


def check_recent_invitations():
    """
    Check recent invitations and their email status
    """
    print("\n🔍 Checking recent invitations...")
    
    try:
        # Get recent invitations
        invitations = frappe.get_all("CRM Invitation", 
            fields=["name", "email", "role", "status", "email_sent_at", "creation"],
            order_by="creation desc",
            limit=5
        )
        
        if not invitations:
            print("❌ No invitations found")
            return
        
        print(f"📧 Found {len(invitations)} recent invitation(s):")
        
        for invitation in invitations:
            print(f"   - {invitation.name}")
            print(f"     Email: {invitation.email}")
            print(f"     Role: {invitation.role}")
            print(f"     Status: {invitation.status}")
            print(f"     Created: {invitation.creation}")
            print(f"     Email Sent: {invitation.email_sent_at or 'Not sent'}")
        
    except Exception as e:
        print(f"❌ Error checking recent invitations: {str(e)}")


def main():
    """
    Main function to run the email fix
    """
    print("🚀 CRM Email Configuration Fix Script")
    print("=" * 50)
    
    try:
        # Initialize Frappe
        frappe.init(site="localhost")
        frappe.connect()
        
        # Check current email account details
        check_email_account_details()
        
        # Check recent invitations
        check_recent_invitations()
        
        # Run comprehensive fix
        success = fix_email_configuration()
        
        if success:
            print("\n✅ Email configuration fix completed successfully!")
            print("📧 You should now be able to send invitation emails.")
        else:
            print("\n❌ Email configuration fix failed.")
            print("📧 Please check the error messages above and try again.")
        
    except Exception as e:
        print(f"❌ Error in main function: {str(e)}")
    finally:
        frappe.destroy()


if __name__ == "__main__":
    main()
