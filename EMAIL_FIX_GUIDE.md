# Email Configuration Fix Guide

## Problem
Emails are not being sent when inviting users to the CRM system.

## Root Cause Analysis
The issue is with the Frappe email system configuration. While the SMTP credentials are correct (as verified by direct testing), the Frappe email account configuration has some issues that prevent proper email delivery.

## Solution

### Step 1: Verify SMTP Configuration
The SMTP configuration has been tested and is working correctly:
- **SMTP Server**: smtpout.secureserver.net
- **SMTP Port**: 465
- **Username**: information@variphi.com
- **Password**: Nextneural@2402
- **SSL**: Enabled

### Step 2: Fix Email Account Configuration

#### Option A: Using Docker (Recommended)
If you're using the Docker setup:

1. **Stop the current containers**:
   ```bash
   cd docker
   docker-compose down
   ```

2. **Start the containers**:
   ```bash
   docker-compose up -d
   ```

3. **The email fix will be applied automatically** during container startup.

#### Option B: Manual Fix
If you need to apply the fix manually:

1. **Run the comprehensive email fix script**:
   ```bash
   python3 comprehensive_email_fix.py
   ```

2. **Or run the existing fix script**:
   ```bash
   python3 docker/fix_email_final.py
   ```

### Step 3: Verify the Fix

#### Check Email Account Status
The fix script will:
- ✅ Create/update the email account with proper configuration
- ✅ Set it as the default outgoing email account
- ✅ Test the SMTP connection
- ✅ Create a test invitation to verify email sending

#### Expected Output
You should see output similar to:
```
🔧 Fixing email account configuration directly...
✅ Email account already exists: Variphi CRM
✅ Fixed name field
✅ Email account configuration fixed successfully
📧 Default outgoing email accounts: 1
   - Variphi CRM: information@variphi.com
```

### Step 4: Test Invitation Email

1. **Go to the CRM frontend**
2. **Navigate to Settings → Invite Users**
3. **Enter an email address and select a role**
4. **Click "Send Invitation"**
5. **Check if the email is received**

## What the Fix Does

### 1. Email Account Configuration
- Creates/updates the email account with proper SMTP settings
- Sets the correct name field to prevent encoding errors
- Configures SSL/TLS settings properly
- Sets the account as default outgoing

### 2. Enhanced Email Functions
- Improved error handling in email sending
- Better SMTP validation
- Fallback email sending mechanisms
- Comprehensive email status checking

### 3. CRM Invitation Integration
- Fixed the invitation email sending process
- Enhanced template rendering
- Better error logging and debugging

## Troubleshooting

### If emails still don't send:

1. **Check Email Queue**:
   ```bash
   # In Frappe bench console
   bench --site crm.localhost console
   ```
   ```python
   import frappe
   email_queue = frappe.get_all("Email Queue", filters={"status": "Failed"})
   print(f"Failed emails: {len(email_queue)}")
   ```

2. **Check Email Account**:
   ```python
   email_accounts = frappe.get_all("Email Account", filters={"default_outgoing": 1})
   for acc in email_accounts:
       print(f"Account: {acc.name}")
   ```

3. **Test SMTP Connection**:
   ```python
   from crm.utils.email_config import test_email_connection
   success, message = test_email_connection()
   print(f"Test result: {success}, Message: {message}")
   ```

### Common Issues and Solutions

1. **"No default email account configured"**
   - Run the email fix script again
   - Check if the email account was created properly

2. **"Authentication failed"**
   - Verify SMTP credentials
   - Check if the email provider requires app-specific passwords

3. **"Connection failed"**
   - Check firewall settings
   - Verify SMTP server and port
   - Test with a simple SMTP client

4. **"Template not found"**
   - Ensure the email template exists at `crm/templates/emails/crm_invitation.html`
   - Check template syntax and variables

## API Endpoints for Testing

The CRM system includes several API endpoints for testing email functionality:

1. **Configure Email Settings**:
   ```
   POST /api/method/crm.api.configure_email_settings
   ```

2. **Test Email Configuration**:
   ```
   POST /api/method/crm.api.test_email_configuration
   ```

3. **Get Email Status**:
   ```
   GET /api/method/crm.api.get_email_status
   ```

4. **Test Invitation Email**:
   ```
   POST /api/method/crm.api.test_invitation_email_sending
   ```

## Frontend Testing

The CRM frontend includes email configuration and testing tools:

1. **Go to Settings → Email Configuration**
2. **Click "Configure Default"** to set up email settings
3. **Click "Test Email"** to verify basic email sending
4. **Click "Test Invitation"** to test invitation emails
5. **Use the debug tools** to troubleshoot issues

## Monitoring

After applying the fix, monitor:

1. **Email Queue Status**: Check for failed emails
2. **Invitation Status**: Verify emails are being sent
3. **SMTP Logs**: Monitor for connection issues
4. **User Feedback**: Confirm users receive invitation emails

## Support

If you continue to experience issues:

1. **Check the Frappe logs** for detailed error messages
2. **Run the comprehensive email fix script** again
3. **Verify SMTP credentials** with your email provider
4. **Test with a different email provider** if needed

## Files Modified

The following files have been updated to fix the email issues:

1. `crm/utils/email_config.py` - Enhanced email configuration functions
2. `crm/fcrm/doctype/crm_invitation/crm_invitation.py` - Fixed invitation email sending
3. `crm/api/__init__.py` - Added email testing API endpoints
4. `docker/init.sh` - Automatic email fix on container startup
5. `comprehensive_email_fix.py` - Comprehensive fix script

## Success Criteria

The email system is working correctly when:

- ✅ Email account is properly configured
- ✅ SMTP connection test passes
- ✅ Test invitation email is sent successfully
- ✅ Users receive invitation emails when invited
- ✅ No failed emails in the email queue
