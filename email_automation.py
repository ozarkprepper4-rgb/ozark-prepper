#!/usr/bin/env python3
"""
Email Automation for Ozark Prepper Storefront
Lead magnet: Emergency Water Filtration Guide
"""

import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import datetime

class EmailAutomation:
    def __init__(self):
        self.smtp_server = 'smtp.gmail.com'
        self.smtp_port = 587
        self.sender_email = 'ozarkprepper4@gmail.com'
        # NEVER store a real password in this file. Read it from the vault or
        # the environment at send time. If it is missing, refuse to send.
        self.sender_password = os.environ.get("OZARK_GMAIL_APP_PASSWORD")
        
    def create_welcome_email(self, recipient_email, subscriber_name):
        """Send welcome email with free lead magnet"""
        subject = "🚨 Free Guide: How to Filter Water in an Emergency"
        
        body = f"""Hi {subscriber_name or 'there'},
        
In an emergency, clean water isn't a luxury—it's survival.

Your body can survive weeks without food, but only 3 days without water.

I want to help you be prepared.

Download my free "Emergency Water Filtration Guide" – it shows you:
✓ The 7-step water filtration process
✓ How to spot contaminated water
✓ When to use store-bought filters
✓ Common mistakes to avoid

[Download Your Free Guide]

This guide is my gift to you. No strings attached.

Stay prepared,

The Ozark Prepper Team
[Storefront Link]
"""
        
        return self.create_email(subject, body, recipient_email)
    
    def create_value_email(self, recipient_email, subscriber_name, blog_post_url):
        """Send value email with new blog post"""
        subject = "💧 The Ultimate Prepper's Budget Guide"
        
        body = f"""Hi {subscriber_name or 'there'},
        
Want to start prepping without breaking the bank?

I just published a free guide: "The Ultimate Prepper's Budget Guide"

In it, you'll learn:
✓ How to assess your needs and prioritize
✓ How to use what you already have
✓ How to shop smart on any budget
✓ The 7 essentials you need to start

Here's the link: {blog_post_url}

Stay prepared,

The Ozark Prepper Team
[Storefront Link]
"""
        
        return self.create_email(subject, body, recipient_email)
    
    def create_sales_email(self, recipient_email, subscriber_name, discount_code):
        """Send sales email with discount"""
        subject = f"🔥 Ready to start prepping? Get {discount_code}"
        
        body = f"""Hi {subscriber_name or 'there'},
        
Ready to take the next step?

I've put together the best prepping kit at the best price:

- Emergency Checklist: $4.99
- The Simplest Backup Solar Setup: $4.99
- Starting Preps on a Tight Budget: $9.99
- All 5 Books Bundle: $36.99

USE CODE: {discount_code}
Get 15% OFF your first purchase!

[Shop the Storefront]
"""
        
        return self.create_email(subject, body, recipient_email)
    
    def create_final_call_email(self, recipient_email, subscriber_name, deadline):
        """Send final call email"""
        subject = f"⏰ Last chance: {deadline}"
        
        body = f"""Hi {subscriber_name or 'there'},
        
This offer ends at {deadline}:
[Specific time/date]

Get the complete Ozark Prepper bundle:
✓ All 5 ebooks
✓ Free emergency guide
✓ Priority support
✓ Printable checklists

Don't miss out on this limited-time offer.

[Grab Your Bundle Now]
"""
        
        return self.create_email(subject, body, recipient_email)
    
    def create_email(self, subject, body, recipient_email):
        """Create email message"""
        msg = MIMEMultipart()
        msg['From'] = self.sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject
        msg['Date'] = datetime.datetime.now().strftime("%a, %d %b %Y %H:%M:%S %Z")
        msg.attach(MIMEText(body, 'plain'))
        return msg
    
    def send_email(self, msg):
        """Send email via SMTP"""
        if not self.sender_password:
            return False, "Refusing to send: no Gmail app password configured (set OZARK_GMAIL_APP_PASSWORD)."
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            return True, "Email sent successfully"
        except Exception as e:
            return False, str(e)
    
    def send_welcome_sequence(self, recipient_email, subscriber_name):
        """Send welcome sequence (2 emails)"""
        # Email 1: Welcome + free guide
        msg1 = self.create_welcome_email(recipient_email, subscriber_name)
        success1, msg1_result = self.send_email(msg1)
        print(f"Welcome email: {msg1_result}")
        
        # Email 2: Value email
        blog_post_url = "https://ozarkprepper4-rgb.github.io/ozark-prepper/blog/budget-prepping-guide"
        msg2 = self.create_value_email(recipient_email, subscriber_name, blog_post_url)
        success2, msg2_result = self.send_email(msg2)
        print(f"Value email: {msg2_result}")
        
        return success1 and success2


if __name__ == "__main__":
    automation = EmailAutomation()
    success = automation.send_welcome_sequence(
        "test@example.com", 
        "Test User"
    )
    print(f"Email sequence: {'Sent successfully' if success else 'Failed'}")
