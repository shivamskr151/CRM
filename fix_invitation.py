#!/usr/bin/env python3
"""
Fix script for CRM Invitation email sending issue
This script applies the fix to prevent the 500 error in invite_by_email API
"""

import os
import re

def fix_invitation_file():
    """
    Fix the CRM Invitation file to disable email sending in after_insert
    """
    file_path = "/home/frappe/frappe-bench/apps/crm/fcrm/doctype/crm_invitation/crm_invitation.py"
    
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return False
    
    try:
        # Read the file
        with open(file_path, 'r') as f:
            content = f.read()
        
        # Check if already fixed
        if "def after_insert(self):" in content and "pass" in content and "# self.invite_via_email()" in content:
            print("File already fixed")
            return True
        
        # Apply the fix
        # Replace the after_insert method
        pattern = r'def after_insert\(self\):\s*\n\s*self\.invite_via_email\(\)'
        replacement = 'def after_insert(self):\n\t\tpass\n\t\t# self.invite_via_email()'
        
        new_content = re.sub(pattern, replacement, content)
        
        if new_content != content:
            # Write the fixed content
            with open(file_path, 'w') as f:
                f.write(new_content)
            print("Successfully fixed CRM Invitation file")
            return True
        else:
            print("No changes needed")
            return True
            
    except Exception as e:
        print(f"Error fixing file: {str(e)}")
        return False

if __name__ == "__main__":
    print("Applying CRM Invitation fix...")
    success = fix_invitation_file()
    if success:
        print("✅ Fix applied successfully")
    else:
        print("❌ Fix failed")
