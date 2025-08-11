#!/usr/bin/env python3
"""
Email Account Setup Runner

This script runs the email account setup with the provided SMTP settings.
Run this script from the CRM root directory.
"""

import os
import sys

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    """Main function to run the email setup"""
    try:
        # Import and run the setup
        from setup_email_account import setup_email_account
        
        print("🚀 Email Account Setup Runner")
        print("=" * 50)
        
        # Run the setup
        success = setup_email_account()
        
        if success:
            print("\n" + "=" * 50)
            print("✅ Setup completed successfully!")
            print("\nNext steps:")
            print("1. Go to Settings > Email Account in your CRM")
            print("2. Verify the email account is configured correctly")
            print("3. Test sending an email from the CRM")
        else:
            print("\n" + "=" * 50)
            print("❌ Setup failed!")
            print("Please check the error messages above and try again.")
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure you're running this script from the CRM root directory.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
