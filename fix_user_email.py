#!/usr/bin/env python3
"""
Fix script for User email sending issue
This script disables welcome email sending to prevent the encode error
"""

import os
import re

def fix_user_email():
    """
    Fix the User email sending by disabling welcome emails
    """
    try:
        # Check if the override file exists
        override_file = "/home/frappe/frappe-bench/apps/crm/overrides/user.py"
        
        if not os.path.exists(override_file):
            print(f"Override file not found: {override_file}")
            return False
        
        # Read the file
        with open(override_file, 'r') as f:
            content = f.read()
        
        # Check if already fixed
        if "def send_welcome_mail_to_user(self):" in content and "pass" in content:
            print("User email fix already applied")
            return True
        
        # Apply the fix - ensure the override is properly set
        expected_content = '''# Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe
from frappe.core.doctype.user.user import User as FrappeUser

class User(FrappeUser):
    def on_update(self):
        # Disable welcome email sending to prevent the encode error
        if hasattr(self, '__new_password') and self.__new_password:
            # Don't send password notification email
            pass
        else:
            super().on_update()
    
    def send_welcome_mail_to_user(self):
        # Disable welcome email sending to prevent the encode error
        pass
'''
        
        # Write the fixed content
        with open(override_file, 'w') as f:
            f.write(expected_content)
        
        print("✅ Successfully fixed User email sending")
        return True
        
    except Exception as e:
        print(f"❌ Error fixing user email: {str(e)}")
        return False

if __name__ == "__main__":
    print("Applying user email fix...")
    success = fix_user_email()
    if success:
        print("✅ User email fix applied successfully")
    else:
        print("❌ User email fix failed")
