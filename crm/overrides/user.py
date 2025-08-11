# Copyright (c) 2024, Frappe Technologies Pvt. Ltd. and contributors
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
