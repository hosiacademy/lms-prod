#!/usr/bin/env python
"""
Masterclasses Schedule Update Script 2026/2027

Updates masterclasses with new schedule starting April 15, 2026
Covers: Zimbabwe, Kenya, Zambia, South Africa

Run: docker-compose run --rm backend python update_masterclasses_schedule.py
"""

import os
import sys
import django
from datetime import datetime

# Setup Django
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.masterclasses.models import Masterclass
from django.utils import timezone

# Masterclasses Schedule Data - Using correct model fields
# Model fields: title, stream_type, tier, country_code, country_name, start_date, end_date, price_physical, price_online, status, is_featured, city, venue, description, focus_area
MASTERCLASSES_2026_2027 = [
    # Q1 2026 - April (Regional: ZW, KE, ZM)
    {'title': 'AI+ Finance™', 'country_code': 'ZW', 'start_date': '2026-04-15', 'end_date': '2026-04-17', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Finance™', 'country_code': 'KE', 'start_date': '2026-04-22', 'end_date': '2026-04-24', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Developer™', 'country_code': 'ZW', 'start_date': '2026-04-22', 'end_date': '2026-04-26', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Developer™', 'country_code': 'KE', 'start_date': '2026-04-29', 'end_date': '2026-05-03', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Finance™', 'country_code': 'ZM', 'start_date': '2026-04-29', 'end_date': '2026-05-01', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    
    # Q1 2026 - May
    {'title': 'AI+ Human Resources™', 'country_code': 'ZW', 'start_date': '2026-05-04', 'end_date': '2026-05-06', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Developer™', 'country_code': 'ZM', 'start_date': '2026-05-06', 'end_date': '2026-05-10', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Human Resources™', 'country_code': 'KE', 'start_date': '2026-05-11', 'end_date': '2026-05-13', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Engineer™', 'country_code': 'ZW', 'start_date': '2026-05-11', 'end_date': '2026-05-15', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Engineer™', 'country_code': 'KE', 'start_date': '2026-05-18', 'end_date': '2026-05-22', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Human Resources™', 'country_code': 'ZM', 'start_date': '2026-05-18', 'end_date': '2026-05-20', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Engineer™', 'country_code': 'ZM', 'start_date': '2026-05-25', 'end_date': '2026-05-29', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    
    # Q1 2026 - June
    {'title': 'AI+ Supply Chain™', 'country_code': 'ZW', 'start_date': '2026-06-01', 'end_date': '2026-06-03', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Supply Chain™', 'country_code': 'KE', 'start_date': '2026-06-08', 'end_date': '2026-06-10', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Vibe Coder™', 'country_code': 'ZW', 'start_date': '2026-06-08', 'end_date': '2026-06-12', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Vibe Coder™', 'country_code': 'KE', 'start_date': '2026-06-15', 'end_date': '2026-06-19', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Supply Chain™', 'country_code': 'ZM', 'start_date': '2026-06-15', 'end_date': '2026-06-17', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Vibe Coder™', 'country_code': 'ZM', 'start_date': '2026-06-22', 'end_date': '2026-06-26', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    
    # South Africa Q1 2026 (Independent Schedule)
    {'title': 'AI+ Finance™', 'country_code': 'ZA', 'start_date': '2026-04-15', 'end_date': '2026-04-17', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Developer™', 'country_code': 'ZA', 'start_date': '2026-04-20', 'end_date': '2026-04-25', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Human Resources™', 'country_code': 'ZA', 'start_date': '2026-05-06', 'end_date': '2026-05-08', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Engineer™', 'country_code': 'ZA', 'start_date': '2026-05-11', 'end_date': '2026-05-15', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Supply Chain™', 'country_code': 'ZA', 'start_date': '2026-06-03', 'end_date': '2026-06-05', 'stream_type': 'professional', 'tier': 'standard', 'price_physical': 1500, 'price_online': 1200, 'status': 'scheduled', 'is_featured': True},
    {'title': 'AI+ Vibe Coder™', 'country_code': 'ZA', 'start_date': '2026-06-08', 'end_date': '2026-06-12', 'stream_type': 'technical', 'tier': 'standard', 'price_physical': 2500, 'price_online': 2000, 'status': 'scheduled', 'is_featured': True},
    
    # $5 Test Masterclass (Keep for payment testing) - country_code can be null
    {'title': '$5 Test Masterclass - Payment Testing', 'country_code': None, 'start_date': '2026-04-01', 'end_date': '2026-04-01', 'stream_type': 'professional', 'tier': 'basic', 'price_physical': 5, 'price_online': 5, 'status': 'scheduled', 'is_featured': False},
]


def update_masterclasses():
    """Update or create masterclasses with new schedule"""
    
    print("=" * 80)
    print("🎓 MASTERCLASSES SCHEDULE UPDATE 2026/2027")
    print("=" * 80)
    print()
    
    created_count = 0
    updated_count = 0
    skipped_count = 0
    
    for mc_data in MASTERCLASSES_2026_2027:
        try:
            # Check if masterclass already exists (by title + start_date + country)
            existing = Masterclass.objects.filter(
                title=mc_data['title'],
                start_date=mc_data['start_date'],
                country_code=mc_data['country_code']
            ).first()
            
            if existing:
                # Update existing
                for key, value in mc_data.items():
                    if hasattr(existing, key):
                        setattr(existing, key, value)
                existing.save()
                updated_count += 1
                print(f"✅ UPDATED: {mc_data['title']} ({mc_data['country_code']}) - {mc_data['start_date']}")
            else:
                # Create new
                Masterclass.objects.create(**mc_data)
                created_count += 1
                print(f"✅ CREATED: {mc_data['title']} ({mc_data['country_code']}) - {mc_data['start_date']}")
                
        except Exception as e:
            skipped_count += 1
            print(f"❌ SKIPPED: {mc_data.get('title', 'Unknown')} - Error: {str(e)}")
    
    print()
    print("=" * 80)
    print(f"📊 SUMMARY")
    print("=" * 80)
    print(f"✅ Created: {created_count}")
    print(f"✅ Updated: {updated_count}")
    print(f"❌ Skipped: {skipped_count}")
    print(f"📅 Total Schedule: {created_count + updated_count} masterclasses")
    print()
    print("🎯 Schedule Period: April 2026 - March 2027")
    print("🌍 Countries: Zimbabwe (ZW), Kenya (KE), Zambia (ZM), South Africa (ZA)")
    print("💵 Test Masterclass: $5 payment testing (kept)")
    print("=" * 80)


if __name__ == '__main__':
    update_masterclasses()
