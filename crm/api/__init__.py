import frappe
from bs4 import BeautifulSoup
from frappe.core.api.file import get_max_file_size
from frappe.translate import get_all_translations
from frappe.utils import cstr, split_emails, validate_email_address
from frappe.utils.modules import get_modules_from_all_apps_for_user
from frappe.utils.telemetry import POSTHOG_HOST_FIELD, POSTHOG_PROJECT_FIELD


@frappe.whitelist(allow_guest=True)
def get_translations():
	if frappe.session.user != "Guest":
		language = frappe.db.get_value("User", frappe.session.user, "language")
	else:
		language = frappe.db.get_single_value("System Settings", "language")

	return get_all_translations(language)


@frappe.whitelist()
def get_user_signature():
	user = frappe.session.user
	user_email_signature = (
		frappe.db.get_value(
			"User",
			user,
			"email_signature",
		)
		if user
		else None
	)

	signature = user_email_signature or frappe.db.get_value(
		"Email Account",
		{"default_outgoing": 1, "add_signature": 1},
		"signature",
	)

	if not signature:
		return

	soup = BeautifulSoup(signature, "html.parser")
	html_signature = soup.find("div", {"class": "ql-editor read-mode"})
	_signature = None
	if html_signature:
		_signature = html_signature.renderContents()
	content = ""
	if cstr(_signature) or signature:
		content = f'<br><p class="signature">{signature}</p>'
	return content


@frappe.whitelist()
def get_posthog_settings():
	return {
		"posthog_project_id": frappe.conf.get(POSTHOG_PROJECT_FIELD),
		"posthog_host": frappe.conf.get(POSTHOG_HOST_FIELD),
		"enable_telemetry": frappe.get_system_settings("enable_telemetry"),
		"telemetry_site_age": frappe.utils.telemetry.site_age(),
	}


def check_app_permission():
	if frappe.session.user == "Administrator":
		return True

	allowed_modules = get_modules_from_all_apps_for_user()
	allowed_modules = [x["module_name"] for x in allowed_modules]
	if "FCRM" not in allowed_modules:
		return False

	roles = frappe.get_roles()
	if any(
		role in ["System Manager", "Sales User", "Sales Manager"] for role in roles
	):
		return True

	return False


@frappe.whitelist(allow_guest=True)
def accept_invitation(key: str | None = None):
	if not key:
		frappe.throw("Invalid or expired key")

	result = frappe.db.get_all("CRM Invitation", filters={"key": key}, pluck="name")
	if not result:
		frappe.throw("Invalid or expired key")

	invitation = frappe.get_doc("CRM Invitation", result[0])
	invitation.accept()
	invitation.reload()

	if invitation.status == "Accepted":
		frappe.local.login_manager.login_as(invitation.email)
		frappe.local.response["type"] = "redirect"
		frappe.local.response["location"] = "/crm"


@frappe.whitelist()
def invite_by_email(emails: str, role: str):
	frappe.only_for(["Sales Manager", "System Manager"])

	try:
		if role not in ["System Manager", "Sales Manager", "Sales User"]:
			frappe.throw("Cannot invite for this role")

		if not emails:
			return {
				"existing_members": [],
				"existing_invites": [],
				"to_invite": [],
			}

		email_string = validate_email_address(emails, throw=False)
		email_list = split_emails(email_string)
		if not email_list:
			return {
				"existing_members": [],
				"existing_invites": [],
				"to_invite": [],
			}

		existing_members = frappe.db.get_all("User", filters={"email": ["in", email_list]}, pluck="email")
		existing_invites = frappe.db.get_all(
			"CRM Invitation",
			filters={
				"email": ["in", email_list],
				"role": ["in", ["System Manager", "Sales Manager", "Sales User"]],
			},
			pluck="email",
		)

		to_invite = list(set(email_list) - set(existing_members) - set(existing_invites))

		# Ensure email configuration is set up before creating invitations
		from crm.utils.email_config import configure_email_settings
		email_config_success = configure_email_settings()
		
		if not email_config_success:
			frappe.log_error("Failed to configure email settings", "CRM Invitation Error")

		successful_invites = []
		failed_invites = []

		for email in to_invite:
			try:
				# Create invitation using the proper document creation
				invitation = frappe.get_doc({
					"doctype": "CRM Invitation",
					"email": email,
					"role": role
				})
				invitation.insert(ignore_permissions=True)
				successful_invites.append(email)
				
			except Exception as e:
				frappe.log_error(f"Failed to create invitation for {email}: {str(e)}", "CRM Invitation Error")
				failed_invites.append(email)

		# Log the results
		if successful_invites:
			frappe.logger().info(f"Successfully created invitations for: {', '.join(successful_invites)}")
		if failed_invites:
			frappe.logger().error(f"Failed to create invitations for: {', '.join(failed_invites)}")

		return {
			"existing_members": existing_members,
			"existing_invites": existing_invites,
			"to_invite": to_invite,
			"successful_invites": successful_invites,
			"failed_invites": failed_invites,
		}
	except Exception as e:
		frappe.log_error(f"Error in invite_by_email: {str(e)}", "CRM API Error")
		frappe.throw(f"Failed to send invitations: {str(e)}")


@frappe.whitelist()
def get_file_uploader_defaults(doctype: str):
	max_number_of_files = None
	make_attachments_public = False
	if doctype:
		meta = frappe.get_meta(doctype)
		max_number_of_files = meta.get("max_attachments")
		make_attachments_public = meta.get("make_attachments_public")

	return {
		"allowed_file_types": frappe.get_system_settings("allowed_file_extensions"),
		"max_file_size": get_max_file_size(),
		"max_number_of_files": max_number_of_files,
		"make_attachments_public": bool(make_attachments_public),
	}


@frappe.whitelist()
def configure_email_settings():
	"""
	Configure email settings with validated SMTP configuration
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import configure_smtp_settings
		success, message = configure_smtp_settings()
		
		return {
			"success": success,
			"message": message
		}
			
	except Exception as e:
		frappe.log_error(f"Error in configure_email_settings API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"message": f"Error configuring email settings: {str(e)}"
		}


@frappe.whitelist()
def test_email_configuration():
	"""
	Test the email configuration with validated SMTP settings
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import test_email_connection
		success, message = test_email_connection()
		
		return {
			"success": success,
			"message": message
		}
		
	except Exception as e:
		frappe.log_error(f"Error in test_email_configuration API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"message": f"Error testing email configuration: {str(e)}"
		}


@frappe.whitelist()
def validate_smtp_settings(smtp_config):
	"""
	Validate SMTP settings before configuration
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import validate_smtp_configuration
		
		# Parse the SMTP configuration
		if isinstance(smtp_config, str):
			import json
			smtp_config = json.loads(smtp_config)
		
		success, message = validate_smtp_configuration(
			smtp_config.get("smtp_server"),
			smtp_config.get("smtp_port"),
			smtp_config.get("login"),
			smtp_config.get("password"),
			smtp_config.get("use_ssl_for_outgoing", True),
			smtp_config.get("use_tls", False)
		)
		
		return {
			"success": success,
			"message": message
		}
		
	except Exception as e:
		frappe.log_error(f"Error in validate_smtp_settings API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"message": f"Error validating SMTP settings: {str(e)}"
		}


@frappe.whitelist()
def get_smtp_configuration():
	"""
	Get current SMTP configuration
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import get_smtp_configuration
		smtp_config = get_smtp_configuration()
		
		return {
			"success": True,
			"smtp_config": smtp_config
		}
		
	except Exception as e:
		frappe.log_error(f"Error in get_smtp_configuration API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"error": str(e)
		}


@frappe.whitelist()
def configure_custom_smtp(smtp_config):
	"""
	Configure custom SMTP settings
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import configure_smtp_settings
		
		# Parse the SMTP configuration
		if isinstance(smtp_config, str):
			import json
			smtp_config = json.loads(smtp_config)
		
		success, message = configure_smtp_settings(smtp_config)
		
		return {
			"success": success,
			"message": message
		}
		
	except Exception as e:
		frappe.log_error(f"Error in configure_custom_smtp API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"message": f"Error configuring custom SMTP: {str(e)}"
		}


@frappe.whitelist()
def create_test_invitation():
	"""
	Create a test invitation to debug the email sending process
	"""
	frappe.only_for(["System Manager"])
	
	try:
		# Create a test invitation
		test_email = "test@example.com"
		test_role = "Sales User"
		
		# Check if invitation already exists
		existing_invitation = frappe.db.exists("CRM Invitation", {"email": test_email})
		if existing_invitation:
			invitation = frappe.get_doc("CRM Invitation", existing_invitation)
		else:
			invitation = frappe.get_doc({
				"doctype": "CRM Invitation",
				"email": test_email,
				"role": test_role
			})
			invitation.insert(ignore_permissions=True)
		
		# Manually trigger email sending
		email_sent = invitation.invite_via_email()
		
		return {
			"success": email_sent,
			"invitation_name": invitation.name,
			"email_sent_at": invitation.email_sent_at,
			"status": invitation.status,
			"message": "Test invitation created and email sent" if email_sent else "Test invitation created but email failed"
		}
		
	except Exception as e:
		frappe.log_error(f"Error in create_test_invitation: {str(e)}", "CRM Test Error")
		return {"success": False, "error": str(e)}


@frappe.whitelist()
def debug_invitation_system():
	"""
	Debug function to check invitation system status
	"""
	frappe.only_for(["System Manager"])
	
	try:
		# Check email configuration
		from crm.utils.email_config import configure_smtp_settings, test_email_connection, get_email_configuration_status
		email_config_success, email_config_message = configure_smtp_settings()
		
		# Test email connection
		test_success, test_message = test_email_connection()
		
		# Get comprehensive email status
		email_status = get_email_configuration_status()
		
		return {
			"email_config_success": email_config_success,
			"email_config_message": email_config_message,
			"email_test_success": test_success,
			"email_test_message": test_message,
			"email_status": email_status
		}
		
	except Exception as e:
		frappe.log_error(f"Error in debug_invitation_system: {str(e)}", "CRM Debug Error")
		return {"error": str(e)}


@frappe.whitelist()
def get_email_status():
	"""
	Get the current email configuration status
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import get_email_configuration_status
		email_status = get_email_configuration_status()
		
		return {
			"success": True,
			"email_status": email_status
		}
		
	except Exception as e:
		frappe.log_error(f"Error in get_email_status API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"error": str(e)
		}


@frappe.whitelist()
def force_email_configuration():
	"""
	Force email configuration and fix common issues
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import force_email_configuration as force_config
		success = force_config()
		
		if success:
			return {
				"success": True,
				"message": "Email configuration forced successfully"
			}
		else:
			return {
				"success": False,
				"message": "Failed to force email configuration"
			}
			
	except Exception as e:
		frappe.log_error(f"Error in force_email_configuration API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"message": f"Error forcing email configuration: {str(e)}"
		}


@frappe.whitelist()
def check_email_queue():
	"""
	Check email queue status
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import check_email_queue_status
		email_queue = check_email_queue_status()
		
		return {
			"success": True,
			"email_queue": email_queue
		}
		
	except Exception as e:
		frappe.log_error(f"Error in check_email_queue API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"error": str(e)
		}


@frappe.whitelist()
def resend_failed_emails():
	"""
	Resend failed emails from the queue
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import resend_failed_emails as resend_emails
		count = resend_emails()
		
		return {
			"success": True,
			"message": f"Reset {count} failed emails for resending"
		}
		
	except Exception as e:
		frappe.log_error(f"Error in resend_failed_emails API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"error": str(e)
		}


@frappe.whitelist()
def debug_email_system():
	"""
	Comprehensive email system debug
	"""
	frappe.only_for(["System Manager"])
	
	try:
		from crm.utils.email_config import (
			force_email_configuration, 
			check_email_queue_status, 
			resend_failed_emails,
			test_email_connection,
			get_email_configuration_status
		)
		
		# Force email configuration
		config_success = force_email_configuration()
		
		# Get comprehensive email status
		email_status = get_email_configuration_status()
		
		# Check email queue
		email_queue = check_email_queue_status()
		
		# Resend failed emails
		failed_count = resend_failed_emails()
		
		# Test email connection
		test_success, test_message = test_email_connection()
		
		return {
			"config_success": config_success,
			"test_success": test_success,
			"test_message": test_message,
			"email_status": email_status,
			"email_queue_count": len(email_queue),
			"failed_emails_reset": failed_count,
			"email_queue": email_queue
		}
		
	except Exception as e:
		frappe.log_error(f"Error in debug_email_system API: {str(e)}", "CRM API Error")
		return {
			"success": False,
			"error": str(e)
		}


@frappe.whitelist()
def test_invitation_email_sending():
	"""
	Test invitation email sending directly
	"""
	frappe.only_for(["System Manager"])
	
	try:
		# Create a test invitation
		test_email = "test@example.com"
		test_role = "Sales User"
		
		# Check if invitation already exists
		existing_invitation = frappe.db.exists("CRM Invitation", {"email": test_email})
		if existing_invitation:
			invitation = frappe.get_doc("CRM Invitation", existing_invitation)
		else:
			invitation = frappe.get_doc({
				"doctype": "CRM Invitation",
				"email": test_email,
				"role": test_role
			})
			invitation.insert(ignore_permissions=True)
		
		# Force email configuration first
		from crm.utils.email_config import force_email_configuration
		config_success = force_email_configuration()
		
		if not config_success:
			return {
				"success": False,
				"message": "Email configuration failed"
			}
		
		# Manually trigger email sending
		email_sent = invitation.invite_via_email()
		
		return {
			"success": email_sent,
			"invitation_name": invitation.name,
			"email_sent_at": invitation.email_sent_at,
			"status": invitation.status,
			"config_success": config_success,
			"message": "Test invitation created and email sent" if email_sent else "Test invitation created but email failed"
		}
		
	except Exception as e:
		frappe.log_error(f"Error in test_invitation_email_sending: {str(e)}", "CRM Test Error")
		return {"success": False, "error": str(e)}


@frappe.whitelist()
def debug_email_sending_issue():
	"""
	Comprehensive debug for email sending issues
	"""
	frappe.only_for(["System Manager"])
	
	try:
		debug_info = {}
		
		# Check email configuration
		email_accounts = frappe.get_all("Email Account", filters={"default_outgoing": 1}, limit=1)
		debug_info["email_account_exists"] = bool(email_accounts)
		
		if email_accounts:
			email_account = frappe.get_doc("Email Account", email_accounts[0].name)
			debug_info["email_account_details"] = {
				"name": email_account.name,
				"smtp_server": email_account.smtp_server,
				"smtp_port": email_account.smtp_port,
				"email_id": email_account.email_id,
				"use_ssl_for_outgoing": email_account.use_ssl_for_outgoing,
				"use_tls": email_account.use_tls,
				"default_outgoing": email_account.default_outgoing
			}
		
		# Check email template
		template_exists = frappe.db.exists("Email Template", "crm_invitation")
		debug_info["email_template_exists"] = template_exists
		
		if template_exists:
			template = frappe.get_doc("Email Template", "crm_invitation")
			debug_info["email_template_details"] = {
				"subject": template.subject,
				"use_html": template.use_html
			}
		
		# Check recent invitations
		recent_invitations = frappe.get_all("CRM Invitation", 
			filters={"creation": [">", frappe.utils.add_days(frappe.utils.now(), -1)]}, 
			fields=["name", "email", "role", "status", "email_sent_at", "creation"]
		)
		debug_info["recent_invitations"] = recent_invitations
		
		# Check email queue
		email_queue = frappe.get_all("Email Queue", 
			filters={"creation": [">", frappe.utils.add_days(frappe.utils.now(), -1)]}, 
			fields=["name", "recipients", "status", "error", "creation"]
		)
		debug_info["email_queue"] = email_queue
		
		# Test email configuration
		from crm.utils.email_config import force_email_configuration, test_email_connection
		config_success = force_email_configuration()
		test_success, test_message = test_email_connection()
		
		debug_info["config_success"] = config_success
		debug_info["test_success"] = test_success
		debug_info["test_message"] = test_message
		
		return {
			"success": True,
			"debug_info": debug_info
		}
		
	except Exception as e:
		frappe.log_error(f"Error in debug_email_sending_issue: {str(e)}", "CRM Debug Error")
		return {"success": False, "error": str(e)}
