#!/usr/bin/env python3
"""
Simple Email Test Script

This script tests basic SMTP functionality without requiring the full Frappe environment.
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

def test_email_template():
    """Test if email template file exists"""
    print("\n🔍 Checking Email Template...")
    
    try:
        template_path = "crm/templates/emails/crm_invitation.html"
        with open(template_path, 'r') as f:
            content = f.read()
            print("✅ Email template file exists")
            print(f"   Template size: {len(content)} characters")
            return True
    except FileNotFoundError:
        print("❌ Email template file not found")
        return False
    except Exception as e:
        print(f"❌ Error reading template: {e}")
        return False

def test_email_configuration():
    """Test email configuration structure"""
    print("\n🔍 Checking Email Configuration...")
    
    try:
        # Test if the email config module can be imported
        sys.path.append('crm')
        from crm.utils.email_config import validate_smtp_configuration
        
        print("✅ Email configuration module can be imported")
        
        # Test SMTP validation function
        success, message = validate_smtp_configuration(
            "smtpout.secureserver.net", 465, 
            "information@variphi.com", "Nextneural@2402"
        )
        
        if success:
            print("✅ SMTP validation function works")
        else:
            print(f"⚠️  SMTP validation failed: {message}")
        
        return True
        
    except ImportError as e:
        print(f"❌ Cannot import email configuration module: {e}")
        return False
    except Exception as e:
        print(f"❌ Error testing email configuration: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Simple Email Tests")
    print("=" * 50)
    
    tests = [
        ("SMTP Connection", test_smtp_connection),
        ("Email Template", test_email_template),
        ("Email Configuration", test_email_configuration),
    ]
    
    results = {}
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name}...")
        try:
            result = test_func()
            results[test_name] = result
            if result:
                print(f"✅ {test_name} passed")
            else:
                print(f"❌ {test_name} failed")
        except Exception as e:
            print(f"❌ {test_name} error: {str(e)}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name}: {status}")
    
    # Recommendations
    print("\n💡 Recommendations:")
    if not results.get("SMTP Connection", False):
        print("   - Check SMTP server settings")
        print("   - Verify email credentials")
        print("   - Check firewall/network settings")
    
    if not results.get("Email Template", False):
        print("   - Ensure email template file exists")
        print("   - Check template file path")
    
    if not results.get("Email Configuration", False):
        print("   - Check email configuration module")
        print("   - Verify module imports")
    
    return all(results.values())

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
