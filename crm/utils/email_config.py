# Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import get_url
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def configure_email_settings():
	"""
	Configure email settings for the CRM application
	This function sets up the SMTP configuration for proper email delivery
	"""
	
	# Email configuration for variphi.com with updated SMTP settings
	email_settings = {
		"doctype": "Email Account",
		"email_account_name": "Variphi CRM",
		"name": "Variphi CRM",  # This is the key field that was missing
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
		# Additional settings for better compatibility
		"authentication": "login",
		"enable_starttls_auto": 0,
		"openssl_verify_mode": "none"
	}
	
	try:
		# Check if email account already exists
		existing_account = frappe.db.exists("Email Account", {"email_id": "information@variphi.com"})
		
		if existing_account:
			# Update existing email account
			email_account = frappe.get_doc("Email Account", existing_account)
			email_account.update(email_settings)
			# Ensure the name field is set
			email_account.name = "Variphi CRM"
			email_account.save()
			frappe.msgprint("Email account updated successfully")
		else:
			# Create new email account
			email_account = frappe.get_doc({
				"doctype": "Email Account",
				**email_settings
			})
			email_account.insert()
			frappe.msgprint("Email account created successfully")
		
		# Set as default outgoing email account
		frappe.db.set_value("Email Account", email_account.name, "default_outgoing", 1)
		
		# Clear cache to ensure changes take effect
		frappe.clear_cache()
		
		return True
		
	except Exception as e:
		frappe.log_error(f"Failed to configure email settings: {str(e)}", "Email Configuration Error")
		return False


def validate_smtp_configuration(smtp_server, port, username, password, use_ssl=True):
	"""
	Validate SMTP configuration by testing connection
	"""
	try:
		if use_ssl:
			context = ssl.create_default_context()
			server = smtplib.SMTP_SSL(smtp_server, port, context=context)
		else:
			server = smtplib.SMTP(smtp_server, port)
			server.starttls()
		
		server.login(username, password)
		server.quit()
		return True, "SMTP configuration is valid"
		
	except smtplib.SMTPAuthenticationError:
		return False, "Authentication failed - check username and password"
	except smtplib.SMTPConnectError:
		return False, "Connection failed - check server and port"
	except Exception as e:
		return False, f"SMTP validation failed: {str(e)}"


def test_email_connection():
	"""
	Test the current email configuration
	"""
	try:
		# Get default email account
		email_accounts = frappe.get_all("Email Account", filters={"default_outgoing": 1}, limit=1)
		if not email_accounts:
			return False, "No default email account configured"
		
		email_account = frappe.get_doc("Email Account", email_accounts[0].name)
		
		# Test SMTP connection
		success, message = validate_smtp_configuration(
			email_account.smtp_server,
			email_account.smtp_port,
			email_account.login,
			email_account.password,
			email_account.use_ssl_for_outgoing
		)
		
		if success:
			# Try to send a test email
			try:
				frappe.sendmail(
					recipients=email_account.email_id,
					subject="Test Email from CRM",
					message="This is a test email to verify email configuration.",
					now=True
				)
				return True, "Email configuration is working correctly"
			except Exception as e:
				return False, f"SMTP connection works but email sending failed: {str(e)}"
		else:
			return False, message
			
	except Exception as e:
		return False, f"Error testing email connection: {str(e)}"


def force_email_configuration():
	"""
	Force email configuration and fix common issues
	"""
	try:
		# First, ensure email configuration is set up
		config_success = configure_email_settings()
		
		if not config_success:
			return False
		
		# Clear any existing email queue issues
		frappe.db.sql("DELETE FROM `tabEmail Queue` WHERE status='Failed'")
		
		# Clear cache
		frappe.clear_cache()
		
		# Test the configuration
		test_success, test_message = test_email_connection()
		
		if test_success:
			return True
		else:
			frappe.log_error(f"Email configuration test failed: {test_message}", "Email Configuration")
			return False
			
	except Exception as e:
		frappe.log_error(f"Error in force_email_configuration: {str(e)}", "Email Configuration")
		return False


def get_email_configuration_status():
	"""
	Get comprehensive email configuration status
	"""
	try:
		status = {
			"email_account_configured": False,
			"default_outgoing_set": False,
			"smtp_server": None,
			"smtp_port": None,
			"email_id": None,
			"ssl_enabled": False,
			"connection_test": False,
			"email_queue_count": 0,
			"failed_emails": 0
		}
		
		# Check email account
		email_accounts = frappe.get_all("Email Account", filters={"default_outgoing": 1}, limit=1)
		if email_accounts:
			email_account = frappe.get_doc("Email Account", email_accounts[0].name)
			status.update({
				"email_account_configured": True,
				"default_outgoing_set": True,
				"smtp_server": email_account.smtp_server,
				"smtp_port": email_account.smtp_port,
				"email_id": email_account.email_id,
				"ssl_enabled": email_account.use_ssl_for_outgoing
			})
		
		# Test connection
		test_success, _ = test_email_connection()
		status["connection_test"] = test_success
		
		# Check email queue
		email_queue = frappe.get_all("Email Queue", fields=["name", "status"])
		status["email_queue_count"] = len(email_queue)
		status["failed_emails"] = len([e for e in email_queue if e.status == "Failed"])
		
		return status
		
	except Exception as e:
		frappe.log_error(f"Error getting email status: {str(e)}", "Email Status")
		return {"error": str(e)}


def get_email_template_context(invite_link=None, title="Frappe CRM"):
	"""
	Get the context for email templates
	"""
	context = {
		"title": title,
		"site_url": get_url(),
		"company": frappe.defaults.get_global_default("company") or "Variphi",
		"company_address": frappe.defaults.get_global_default("company_address") or "",
		"company_phone": frappe.defaults.get_global_default("company_phone") or "",
		"company_email": frappe.defaults.get_global_default("company_email") or "information@variphi.com",
	}
	
	if invite_link:
		context["invite_link"] = invite_link
	
	return context


def send_invitation_email(recipient_email, invite_link, role="Sales User", invited_by=None):
	"""
	Send invitation email with proper configuration
	"""
	try:
		title = "Frappe CRM"
		template = "crm_invitation"
		
		# Get email context
		context = get_email_template_context(invite_link, title)
		context["role"] = role
		context["invited_by"] = invited_by or frappe.session.user
		
		# Ensure email configuration is set up
		configure_email_settings()
		
		# Try to send email using frappe.sendmail
		frappe.sendmail(
			recipients=recipient_email,
			subject=f"You have been invited to join {title}",
			template=template,
			args=context,
			now=True
		)
		
		frappe.logger().info(f"Invitation email sent to {recipient_email}")
		return True
		
	except Exception as e:
		frappe.log_error(f"Failed to send invitation email to {recipient_email}: {str(e)}", "Email Send Error")
		
		# Fallback: try to send with minimal configuration
		try:
			# Create a simple email without template
			message = f"""
			You have been invited to join {title}
			
			Role: {role}
			Invite Link: {invite_link}
			
			Please click the link above to accept the invitation.
			"""
			
			frappe.sendmail(
				recipients=recipient_email,
				subject=f"You have been invited to join {title}",
				message=message,
				now=True
			)
			frappe.logger().info(f"Fallback invitation email sent to {recipient_email}")
			return True
		except Exception as fallback_error:
			frappe.log_error(f"Fallback email also failed for {recipient_email}: {str(fallback_error)}", "Email Send Error")
			return False


def configure_smtp_settings():
	"""
	Configure SMTP settings with validation
	"""
	try:
		# Configure basic email settings
		config_success = configure_email_settings()
		
		if not config_success:
			return False, "Failed to configure basic email settings"
		
		# Test the configuration
		test_success, test_message = test_email_connection()
		
		if test_success:
			return True, "Email configuration successful and tested"
		else:
			return False, f"Configuration saved but test failed: {test_message}"
			
	except Exception as e:
		return False, f"Error configuring SMTP settings: {str(e)}"


def get_smtp_configuration():
	"""
	Get current SMTP configuration
	"""
	try:
		email_accounts = frappe.get_all("Email Account", filters={"default_outgoing": 1}, limit=1)
		if not email_accounts:
			return None
		
		email_account = frappe.get_doc("Email Account", email_accounts[0].name)
		
		return {
			"smtp_server": email_account.smtp_server,
			"smtp_port": email_account.smtp_port,
			"email_id": email_account.email_id,
			"use_ssl": email_account.use_ssl_for_outgoing,
			"use_tls": email_account.use_tls,
			"domain": email_account.domain
		}
		
	except Exception as e:
		frappe.log_error(f"Error getting SMTP configuration: {str(e)}", "SMTP Config")
		return None


def check_email_queue_status():
	"""
	Check email queue status
	"""
	try:
		email_queue = frappe.get_all("Email Queue", 
			fields=["name", "recipients", "status", "creation", "modified"],
			order_by="creation desc",
			limit=10
		)
		return email_queue
	except Exception as e:
		frappe.log_error(f"Error checking email queue: {str(e)}", "Email Queue")
		return []


def resend_failed_emails():
	"""
	Reset failed emails for retry
	"""
	try:
		failed_count = frappe.db.sql("""
			UPDATE `tabEmail Queue` 
			SET status = 'Not Sent', modified = NOW() 
			WHERE status = 'Failed'
		""")
		frappe.db.commit()
		return len(failed_count) if failed_count else 0
	except Exception as e:
		frappe.log_error(f"Error resetting failed emails: {str(e)}", "Email Queue")
		return 0
