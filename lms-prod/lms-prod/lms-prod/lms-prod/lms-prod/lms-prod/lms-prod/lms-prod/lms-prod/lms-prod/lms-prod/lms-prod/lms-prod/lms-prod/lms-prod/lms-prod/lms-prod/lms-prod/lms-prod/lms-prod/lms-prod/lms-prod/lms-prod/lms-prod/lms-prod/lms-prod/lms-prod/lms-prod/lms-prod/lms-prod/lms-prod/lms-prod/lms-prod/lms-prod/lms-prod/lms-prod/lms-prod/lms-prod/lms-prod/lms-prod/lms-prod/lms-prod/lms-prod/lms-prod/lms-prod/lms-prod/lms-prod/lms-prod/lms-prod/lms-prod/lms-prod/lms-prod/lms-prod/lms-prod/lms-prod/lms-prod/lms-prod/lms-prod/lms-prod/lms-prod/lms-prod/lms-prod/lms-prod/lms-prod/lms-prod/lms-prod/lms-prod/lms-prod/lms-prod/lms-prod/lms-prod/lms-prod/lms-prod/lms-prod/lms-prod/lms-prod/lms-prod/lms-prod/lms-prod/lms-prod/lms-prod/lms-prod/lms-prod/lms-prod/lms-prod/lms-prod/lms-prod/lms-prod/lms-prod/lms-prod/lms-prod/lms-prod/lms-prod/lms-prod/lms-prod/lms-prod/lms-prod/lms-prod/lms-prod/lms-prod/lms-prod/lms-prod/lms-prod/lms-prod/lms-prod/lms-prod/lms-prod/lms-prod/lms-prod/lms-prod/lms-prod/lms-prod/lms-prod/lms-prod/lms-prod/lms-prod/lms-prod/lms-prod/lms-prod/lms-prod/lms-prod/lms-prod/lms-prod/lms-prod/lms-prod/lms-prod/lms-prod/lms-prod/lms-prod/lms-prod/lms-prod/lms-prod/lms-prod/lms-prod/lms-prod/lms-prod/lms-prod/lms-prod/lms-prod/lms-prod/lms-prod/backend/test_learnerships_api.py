#!/usr/bin/env python
"""
Quick test script to verify learnership API setup
Run from backend directory: python test_learnerships_api.py
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.learnerships.models import LearnershipProgramme
from apps.learnerships.serializers import LearnershipProgrammeSerializer

print("=" * 70)
print("LEARNERSHIP API TEST")
print("=" * 70)

# Count total learnerships
total = LearnershipProgramme.objects.count()
print(f"\nTotal learnerships in database: {total}")

if total == 0:
    print("\n⚠️  No learnerships found! Run: python manage.py seed_learnerships")
else:
    print(f"\n✅ Found {total} learnerships\n")

    # Get active learnerships
    active = LearnershipProgramme.objects.filter(active=True)
    print(f"Active learnerships: {active.count()}\n")

    # Show first 3 learnerships
    print("Sample learnerships:")
    print("-" * 70)
    for lp in active[:3]:
        serializer = LearnershipProgrammeSerializer(lp)
        data = serializer.data
        print(f"\nID: {data['id']}")
        print(f"Title: {data['title']}")
        print(f"Role: {data['role_display']}")
        print(f"Specialization (frontend): {data.get('specialization', 'N/A')}")
        print(f"Slug (frontend): {data.get('slug', 'N/A')}")
        print(f"Duration: {data.get('duration_months', 'N/A')} months")
        print(f"Cost: ${data.get('cost_usd', 'N/A')}")
        print(f"Focus: {data.get('focus', 'N/A')[:100]}...")

    print("\n" + "=" * 70)
    print("API Endpoint: http://127.0.0.1:8000/api/v1/learnerships/programmes/")
    print("=" * 70)

print("\n✅ Serializer test complete!")
