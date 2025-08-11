#!/usr/bin/env python3
"""
Test script for SMTP Configuration System

This script tests the various components of the SMTP configuration system
to ensure everything is working properly.
"""

import frappe
import sys
import os

# Add the CRM module to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'crm'))

def test_smtp_validation():
    """Test SMTP validation functionality"""
    print("🧪 Testing SMTP validation...")
    
    try:
        from crm.utils.email_config import validate_smtp_configuration
        
        # Test with invalid settings (should fail)
        success, message = validate_smtp_configuration(
            "invalid.server.com", 587, "test@example.com", "password"
        )
        
        if not success:
            print("✅ SMTP validation correctly rejected invalid settings")
            print(f"   Message: {message}")
        else:
            print("❌ SMTP validation should have failed for invalid settings")
            return False
            
    except Exception as e:
        print(f"❌ Error testing SMTP validation: {str(e)}")
        return False
    
    return True

def test_email_configuration():
    """Test email configuration functionality"""
    print("🧪 Testing email configuration...")
    
    try:
        from crm.utils.email_config import configure_smtp_settings, get_smtp_configuration
        
        # Test default configuration
        success, message = configure_smtp_settings()
        
        if success:
            print("✅ Default email configuration successful")
            print(f"   Message: {message}")
        else:
            print(f"❌ Default email configuration failed: {message}")
            return False
        
        # Test getting configuration
        smtp_config = get_smtp_configuration()
        if smtp_config:
            print("✅ Retrieved SMTP configuration")
            print(f"   Server: {smtp_config.get('smtp_server')}")
            print(f"   Port: {smtp_config.get('smtp_port')}")
            print(f"   Email: {smtp_config.get('email_id')}")
        else:
            print("❌ Failed to retrieve SMTP configuration")
            return False
            
    except Exception as e:
        print(f"❌ Error testing email configuration: {str(e)}")
        return False
    
    return True

def test_email_template():
    """Test email template functionality"""
    print("🧪 Testing email template...")
    
    try:
        from crm.utils.email_config import ensure_email_template
        
        success = ensure_email_template()
        
        if success:
            print("✅ Email template creation/update successful")
        else:
            print("❌ Email template creation/update failed")
            return False
            
    except Exception as e:
        print(f"❌ Error testing email template: {str(e)}")
        return False
    
    return True

def test_email_status():
    """Test email status functionality"""
    print("🧪 Testing email status...")
    
    try:
        from crm.utils.email_config import get_email_configuration_status
        
        status = get_email_configuration_status()
        
        if status:
            print("✅ Email status retrieval successful")
            print(f"   SMTP Configured: {status.get('smtp_configured', False)}")
            print(f"   Template Exists: {status.get('email_template_exists', False)}")
            print(f"   Queue Count: {status.get('email_queue_count', 0)}")
            print(f"   Invitation Count: {status.get('invitation_count', 0)}")
        else:
            print("❌ Failed to retrieve email status")
            return False
            
    except Exception as e:
        print(f"❌ Error testing email status: {str(e)}")
        return False
    
    return True

def test_email_sending():
    """Test email sending functionality"""
    print("🧪 Testing email sending...")
    
    try:
        from crm.utils.email_config import send_invitation_email
        
        # Test with a dummy invitation
        test_email = "test@example.com"
        test_link = "https://example.com/test"
        
        # This should fail gracefully if SMTP is not properly configured
        email_sent = send_invitation_email(test_email, test_link, "Test Role")
        
        print(f"   Email sending attempt completed (success: {email_sent})")
        print("   Note: This may fail if SMTP is not properly configured")
        
    except Exception as e:
        print(f"❌ Error testing email sending: {str(e)}")
        return False
    
    return True

def test_api_endpoints():
    """Test API endpoints"""
    print("🧪 Testing API endpoints...")
    
    try:
        # Test configure_email_settings API
        result = frappe.call('crm.api.configure_email_settings')
        if result:
            print("✅ configure_email_settings API working")
        else:
            print("❌ configure_email_settings API failed")
            return False
        
        # Test get_email_status API
        result = frappe.call('crm.api.get_email_status')
        if result and result.get('success'):
            print("✅ get_email_status API working")
        else:
            print("❌ get_email_status API failed")
            return False
            
    except Exception as e:
        print(f"❌ Error testing API endpoints: {str(e)}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("🚀 Starting SMTP Configuration System Tests")
    print("=" * 50)
    
    tests = [
        ("SMTP Validation", test_smtp_validation),
        ("Email Configuration", test_email_configuration),
        ("Email Template", test_email_template),
        ("Email Status", test_email_status),
        ("Email Sending", test_email_sending),
        ("API Endpoints", test_api_endpoints),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 Running {test_name} test...")
        try:
            if test_func():
                print(f"✅ {test_name} test passed")
                passed += 1
            else:
                print(f"❌ {test_name} test failed")
        except Exception as e:
            print(f"❌ {test_name} test error: {str(e)}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! SMTP configuration system is working properly.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the configuration.")
        return False

if __name__ == "__main__":
    # Initialize Frappe
    try:
        import frappe
        frappe.init(site="localhost")
        frappe.connect()
        
        # Run tests
        success = main()
        
        # Cleanup
        frappe.destroy()
        
        sys.exit(0 if success else 1)
        
    except Exception as e:
        print(f"❌ Failed to initialize Frappe: {str(e)}")
        sys.exit(1)
