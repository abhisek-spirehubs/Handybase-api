#!/usr/bin/env python
"""
Seed the admin user.

Usage:
    python scripts/seed_admin.py
"""

import os, sys, django

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

from dotenv import load_dotenv
load_dotenv()

django.setup()

import mongoengine
mongoengine.connect(
    db=os.environ["DATABASE_NAME"],
    host=os.environ["MONGO_URI"],
)

from django.contrib.auth.hashers import make_password
from apps.accounts.models import User

ADMINS = [
    {
        "email": "admin@handybase.com",
        "password": "Admin@1234",
        "full_name": "Super Admin",
        "role": User.ROLE_ADMIN,
        "status": User.STATUS_ACTIVE,
        "is_email_verified": True,
    },
    {
        "email": "provider@handybase.com",
        "password": "Provider@1234",
        "full_name": "Ramesh Kumar",
        "role": User.ROLE_SERVICE_PROVIDER,
        "status": User.STATUS_ACTIVE,
        "is_email_verified": True,
    },
    {
        "email": "client@handybase.com",
        "password": "Client@1234",
        "full_name": "Priya Sharma",
        "role": User.ROLE_CLIENT,
        "status": User.STATUS_ACTIVE,
        "is_email_verified": True,
    },
]

print("\n" + "=" * 50)
print("  Handybase — Seed Users")
print("=" * 50)

for data in ADMINS:
    if User.objects(email=data["email"]).first():
        print(f"  ⚠  Exists — {data['email']}")
        continue
    plain = data.pop("password")
    user = User(**data, password=make_password(plain))
    user.save()
    print(f"  ✓  [{data['role'].upper()}] {data['email']}  pw: {plain}")

print("=" * 50 + "\n")
