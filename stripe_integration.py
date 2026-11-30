#!/usr/bin/env python3
"""
stripe_integration.py
Automates creation of Stripe products, prices, and checkout payment links
for the Ozark Prepper digital field manuals.
"""

import os
import sys
import json
import subprocess

def get_stripe_key():
    """
    Attempts to read Stripe Secret Key from the secure KeePassXC vault.
    Returns None if not found or on error.
    """
    try:
        # Run query_vault.py programmatically
        res = subprocess.run(
            ["/home/destiny/video_env/bin/python3", "/home/destiny/query_vault.py", "Stripe_API"],
            capture_output=True,
            text=True
        )
        if res.returncode == 0:
            data = json.loads(res.stdout)
            if "password" in data and data["password"]:
                return data["password"]
    except Exception as e:
        print(f"Warning accessing vault for Stripe key: {e}")
    return None

def create_checkout_links():
    key = get_stripe_key()
    
    # Standard fallback URLs if Stripe is not yet configured with a live/test key in the vault
    products_db = {
        "water_filter": {
            "name": "DIY 5-Gallon Water Filter Field Manual",
            "price_cents": 499,
            "url": "https://checkout.stripe.com/c/pay/placeholder_water_filter"
        },
        "preserve_eggs": {
            "name": "How to Preserve Eggs for a Year Without Refrigeration",
            "price_cents": 499,
            "url": "https://checkout.stripe.com/c/pay/placeholder_preserve_eggs"
        },
        "bundle": {
            "name": "Ultimate Ozark Prepper Field Manual Bundle",
            "price_cents": 799,
            "url": "https://checkout.stripe.com/c/pay/placeholder_bundle"
        }
    }
    
    if not key or key.startswith("placeholder") or key == "":
        print("Stripe API key not found in secure vault or is a placeholder. Using pre-configured sandbox/placeholder links.")
        save_links(products_db)
        return products_db

    try:
        import stripe
        stripe.api_key = key
        print("Stripe API Key loaded from secure vault. Syncing products...")
        
        for key_name, info in products_db.items():
            # Check if product already exists to avoid duplicates
            prod_list = stripe.Product.list(limit=10)
            existing_prod = None
            for p in prod_list.auto_paging_iter():
                if p.name == info["name"]:
                    existing_prod = p
                    break
            
            if existing_prod:
                print(f"Product '{info['name']}' already exists on Stripe.")
                product = existing_prod
                # Find or create a price for it
                prices = stripe.Price.list(product=product.id, active=True, limit=1)
                if len(prices.data) > 0:
                    price = prices.data[0]
                else:
                    price = stripe.Price.create(
                        unit_amount=info["price_cents"],
                        currency="usd",
                        product=product.id
                    )
            else:
                print(f"Creating product '{info['name']}' on Stripe...")
                product = stripe.Product.create(
                    name=info["name"],
                    description=f"Official digital field manual from Ozark Prepper. Practical, step-by-step PDF & EPUB eBook formats."
                )
                price = stripe.Price.create(
                    unit_amount=info["price_cents"],
                    currency="usd",
                    product=product.id
                )
            
            # Check for existing active payment link for this price
            existing_link = None
            try:
                links = stripe.PaymentLink.list(limit=100, expand=['data.line_items'])
                for l in links.auto_paging_iter():
                    if hasattr(l, 'line_items') and l.line_items and len(l.line_items.data) > 0:
                        if l.line_items.data[0].price.id == price.id and l.active:
                            existing_link = l
                            break
            except Exception as e_link:
                print(f"Checking existing links detail: {e_link}")
            
            if existing_link:
                payment_link = existing_link
                print(f"Using existing payment link: {payment_link.url}")
            else:
                # Create payment link with success redirect or auto digital delivery instructions
                payment_link = stripe.PaymentLink.create(
                    line_items=[{"price": price.id, "quantity": 1}],
                    after_completion={
                        "type": "redirect",
                        "redirect": {"url": "https://ozarkprepper.github.io/success.html"}
                    }
                )
            
            products_db[key_name]["url"] = payment_link.url
            print(f"Synced '{info['name']}': {payment_link.url}")
            
        save_links(products_db)
        return products_db
        
    except Exception as e:
        print(f"Error syncing with Stripe API: {e}. Falling back to placeholders.")
        save_links(products_db)
        return products_db

def save_links(products_db):
    output_path = "/home/destiny/ozark_prepper/stripe_links.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(products_db, f, indent=2)
    print(f"Stripe payment links saved to: {output_path}")

if __name__ == "__main__":
    create_checkout_links()
