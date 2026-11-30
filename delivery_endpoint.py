#!/usr/bin/env python3
"""
Ozark Prepper - Traffic Generation Delivery Endpoint
Generates content, tracks campaigns, and delivers free guides.
"""

import os
import json
import datetime
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

class TrafficDelivery:
    def __init__(self):
        self.storefront_url = "https://ozarkprepper4-rgb.github.io/ozark-prepper/"
        self.email_sender = "destiny@ozarkprepper.com"
        self.email_password = "test-deliver-2026"
        self.campaigns = self.load_campaigns()
        
    def load_campaigns(self):
        """Load campaign data"""
        data_file = "/home/destiny/ozark_prepper/delivery/campaigns.json"
        if os.path.exists(data_file):
            with open(data_file) as f:
                return json.load(f)
        return {"emails_sent": 0, "visitors": 0, "conversions": 0}
    
    def save_campaigns(self):
        """Save campaign data"""
        data_file = "/home/destiny/ozark_prepper/delivery/campaigns.json"
        with open(data_file, 'w') as f:
            json.dump(self.campaigns, f, indent=2)
    
    def send_email(self, recipient, subject, body):
        """Send email"""
        msg = MIMEMultipart()
        msg['From'] = self.email_sender
        msg['To'] = recipient
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        try:
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(self.email_sender, self.email_password)
            server.send_message(msg)
            server.quit()
            return True, "Email sent"
        except Exception as e:
            return False, str(e)
    
    def welcome_sequence(self, recipient, name):
        """Send welcome email sequence"""
        # Email 1: Welcome + free guide
        subject = "🚨 Free Guide: Emergency Water Filtration"
        body = f"""Hi {name or 'there'},
        
In an emergency, clean water isn't a luxury—it's survival.
[Full welcome email content]
[Download Link]
"""
        success, msg = self.send_email(recipient, subject, body)
        self.campaigns["emails_sent"] += 1
        self.save_campaigns()
        return success
    
    def send_blog_post_notification(self, recipient, blog_post_url):
        """Send blog post notification email"""
        subject = "💧 New Guide: The Ultimate Prepper's Budget Guide"
        body = f"""Hi there,
        
Want to start prepping without breaking the bank?
[Full blog post content]
[Read Now Link]
"""
        success, msg = self.send_email(recipient, subject, body)
        return success
    
    def track_conversion(self, email, storefront_visit):
        """Track conversion"""
        self.campaigns["visitors"] += 1
        if storefront_visit:
            self.campaigns["conversions"] += 1
        self.save_campaigns()

# Run the delivery endpoint
if __name__ == "__main__":
    delivery = TrafficDelivery()
    print("Ozark Prepper Traffic Delivery Endpoint")
    print(f"Storefront: {delivery.storefront_url}")
    print(f"Campaigns: {delivery.campaigns}")
    print("
Ready to start traffic generation!")
