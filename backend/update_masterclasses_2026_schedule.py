#!/usr/bin/env python
"""
Masterclasses Schedule Update 2026/2027
Run: docker-compose run --rm backend python update_masterclasses_2026_schedule.py
"""

import os, sys, django
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.masterclasses.models import Masterclass

# Pricing (from existing masterclasses)
PROFESSIONAL_PRICE = 500.00
PROFESSIONAL_PHYSICAL = 700.00
PROFESSIONAL_ONLINE = 500.00
TECHNICAL_PRICE = 750.00
TECHNICAL_PHYSICAL = 1100.00
TECHNICAL_ONLINE = 750.00
TEST_PRICE = 5.00

def mc(title, country, start, end, stream):
    """Create masterclass with correct pricing"""
    if stream == 'professional':
        return {'title': title, 'country_code': country, 'start_date': start, 'end_date': end, 'stream_type': stream, 'price_physical': PROFESSIONAL_PHYSICAL, 'price_online': PROFESSIONAL_ONLINE}
    else:
        return {'title': title, 'country_code': country, 'start_date': start, 'end_date': end, 'stream_type': stream, 'price_physical': TECHNICAL_PHYSICAL, 'price_online': TECHNICAL_ONLINE}

# Complete 2026/2027 Schedule
SCHEDULE = [
    # Q1 Regional (ZW, KE, ZM)
    mc('AI+ Finance™', 'ZW', '2026-04-15', '2026-04-17', 'professional'), mc('AI+ Finance™', 'KE', '2026-04-22', '2026-04-24', 'professional'), mc('AI+ Developer™', 'ZW', '2026-04-22', '2026-04-26', 'technical'), mc('AI+ Developer™', 'KE', '2026-04-29', '2026-05-03', 'technical'), mc('AI+ Finance™', 'ZM', '2026-04-29', '2026-05-01', 'professional'),
    mc('AI+ Human Resources™', 'ZW', '2026-05-04', '2026-05-06', 'professional'), mc('AI+ Developer™', 'ZM', '2026-05-06', '2026-05-10', 'technical'), mc('AI+ Human Resources™', 'KE', '2026-05-11', '2026-05-13', 'professional'), mc('AI+ Engineer™', 'ZW', '2026-05-11', '2026-05-15', 'technical'), mc('AI+ Engineer™', 'KE', '2026-05-18', '2026-05-22', 'technical'), mc('AI+ Human Resources™', 'ZM', '2026-05-18', '2026-05-20', 'professional'), mc('AI+ Engineer™', 'ZM', '2026-05-25', '2026-05-29', 'technical'),
    mc('AI+ Supply Chain™', 'ZW', '2026-06-01', '2026-06-03', 'professional'), mc('AI+ Supply Chain™', 'KE', '2026-06-08', '2026-06-10', 'professional'), mc('AI+ Vibe Coder™', 'ZW', '2026-06-08', '2026-06-12', 'technical'), mc('AI+ Vibe Coder™', 'KE', '2026-06-15', '2026-06-19', 'technical'), mc('AI+ Supply Chain™', 'ZM', '2026-06-15', '2026-06-17', 'professional'), mc('AI+ Vibe Coder™', 'ZM', '2026-06-22', '2026-06-26', 'technical'),
    # Q1 South Africa
    mc('AI+ Finance™', 'ZA', '2026-04-15', '2026-04-17', 'professional'), mc('AI+ Developer™', 'ZA', '2026-04-20', '2026-04-25', 'technical'), mc('AI+ Human Resources™', 'ZA', '2026-05-06', '2026-05-08', 'professional'), mc('AI+ Engineer™', 'ZA', '2026-05-11', '2026-05-15', 'technical'), mc('AI+ Supply Chain™', 'ZA', '2026-06-03', '2026-06-05', 'professional'), mc('AI+ Vibe Coder™', 'ZA', '2026-06-08', '2026-06-12', 'technical'),
    # Q2 Regional - July
    mc('AI+ Project Manager™', 'ZW', '2026-07-06', '2026-07-08', 'professional'), mc('AI+ Project Manager™', 'KE', '2026-07-13', '2026-07-15', 'professional'), mc('AI+ Project Management Practitioner™', 'ZW', '2026-07-13', '2026-07-15', 'professional'), mc('AI+ Project Management Practitioner™', 'KE', '2026-07-20', '2026-07-22', 'professional'), mc('AI+ Project Manager™', 'ZM', '2026-07-20', '2026-07-22', 'professional'), mc('AI+ Prompt Engineer Level 2™', 'ZW', '2026-07-20', '2026-07-24', 'technical'), mc('AI+ Prompt Engineer Level 2™', 'KE', '2026-07-27', '2026-07-31', 'technical'), mc('AI+ Project Management Practitioner™', 'ZM', '2026-07-27', '2026-07-29', 'professional'), mc('AI+ Prompt Engineer Level 2™', 'ZM', '2026-08-03', '2026-08-07', 'technical'),
    # August
    mc('AI+ Agile Project Management Fundamentals™', 'ZW', '2026-08-03', '2026-08-05', 'professional'), mc('AI+ Agile Project Management Fundamentals™', 'KE', '2026-08-10', '2026-08-12', 'professional'), mc('AI+ Program Director – Practitioner™', 'ZW', '2026-08-10', '2026-08-12', 'professional'), mc('AI+ Program Director – Practitioner™', 'KE', '2026-08-17', '2026-08-19', 'professional'), mc('AI+ Agile Project Management Fundamentals™', 'ZM', '2026-08-17', '2026-08-19', 'professional'), mc('AI+ Context Engineering™', 'ZW', '2026-08-17', '2026-08-21', 'technical'), mc('AI+ Context Engineering™', 'KE', '2026-08-24', '2026-08-28', 'technical'), mc('AI+ Program Director – Practitioner™', 'ZM', '2026-08-24', '2026-08-26', 'professional'), mc('AI+ Context Engineering™', 'ZM', '2026-08-31', '2026-09-04', 'technical'),
    # September
    mc('AI+ Legal™', 'ZW', '2026-09-07', '2026-09-09', 'professional'), mc('AI+ Legal™', 'KE', '2026-09-14', '2026-09-16', 'professional'), mc('AI+ Real Estate™', 'ZW', '2026-09-14', '2026-09-16', 'professional'), mc('AI+ Real Estate™', 'KE', '2026-09-21', '2026-09-23', 'professional'), mc('AI+ Legal™', 'ZM', '2026-09-21', '2026-09-23', 'professional'), mc('AI+ Security Level 1™', 'ZW', '2026-09-21', '2026-09-25', 'technical'), mc('AI+ Security Level 1™', 'KE', '2026-09-28', '2026-10-02', 'technical'), mc('AI+ Real Estate™', 'ZM', '2026-09-28', '2026-09-30', 'professional'), mc('AI+ Security Level 1™', 'ZM', '2026-10-05', '2026-10-09', 'technical'),
    # Q2 South Africa
    mc('AI+ Project Manager™', 'ZA', '2026-07-01', '2026-07-03', 'professional'), mc('AI+ Project Management Practitioner™', 'ZA', '2026-07-08', '2026-07-10', 'professional'), mc('AI+ Prompt Engineer Level 2™', 'ZA', '2026-07-20', '2026-07-24', 'technical'), mc('AI+ Agile Project Management Fundamentals™', 'ZA', '2026-08-05', '2026-08-07', 'professional'), mc('AI+ Program Director – Practitioner™', 'ZA', '2026-08-19', '2026-08-21', 'professional'), mc('AI+ Context Engineering™', 'ZA', '2026-08-24', '2026-08-28', 'technical'), mc('AI+ Legal™', 'ZA', '2026-09-02', '2026-09-04', 'professional'), mc('AI+ Real Estate™', 'ZA', '2026-09-09', '2026-09-11', 'professional'), mc('AI+ Security Level 1™', 'ZA', '2026-09-14', '2026-09-18', 'technical'),
    # Q3 Regional - October
    mc('AI+ Sales™', 'ZW', '2026-10-05', '2026-10-07', 'professional'), mc('AI+ Sales™', 'KE', '2026-10-12', '2026-10-14', 'professional'), mc('AI+ Marketing™', 'ZW', '2026-10-12', '2026-10-14', 'professional'), mc('AI+ Marketing™', 'KE', '2026-10-19', '2026-10-21', 'professional'), mc('AI+ Sales™', 'ZM', '2026-10-19', '2026-10-21', 'professional'), mc('AI+ Security Level 2™', 'ZW', '2026-10-19', '2026-10-23', 'technical'), mc('AI+ Security Level 2™', 'KE', '2026-10-26', '2026-10-30', 'technical'), mc('AI+ Marketing™', 'ZM', '2026-10-26', '2026-10-28', 'professional'), mc('AI+ Security Level 2™', 'ZM', '2026-11-02', '2026-11-06', 'technical'),
    # November
    mc('AI+ Customer Service™', 'ZW', '2026-11-02', '2026-11-04', 'professional'), mc('AI+ Customer Service™', 'KE', '2026-11-09', '2026-11-11', 'professional'), mc('AI+ Product Manager™', 'ZW', '2026-11-09', '2026-11-11', 'professional'), mc('AI+ Product Manager™', 'KE', '2026-11-16', '2026-11-18', 'professional'), mc('AI+ Customer Service™', 'ZM', '2026-11-16', '2026-11-18', 'professional'), mc('AI+ Security Level 3™', 'ZW', '2026-11-16', '2026-11-20', 'technical'), mc('AI+ Security Level 3™', 'KE', '2026-11-23', '2026-11-27', 'technical'), mc('AI+ Product Manager™', 'ZM', '2026-11-23', '2026-11-25', 'professional'), mc('AI+ Security Level 3™', 'ZM', '2026-11-30', '2026-12-04', 'technical'),
    # December
    mc('AI+ Ethics™', 'ZW', '2026-12-07', '2026-12-09', 'professional'), mc('AI+ Ethics™', 'KE', '2026-12-14', '2026-12-16', 'professional'), mc('AI+ Writer™', 'ZW', '2026-12-14', '2026-12-16', 'professional'), mc('AI+ Writer™', 'KE', '2026-12-21', '2026-12-23', 'professional'), mc('AI+ Ethics™', 'ZM', '2026-12-21', '2026-12-23', 'professional'), mc('AI+ Security Compliance™', 'ZW', '2026-12-21', '2026-12-25', 'technical'), mc('AI+ Security Compliance™', 'KE', '2026-12-28', '2027-01-01', 'technical'), mc('AI+ Writer™', 'ZM', '2026-12-28', '2026-12-30', 'professional'), mc('AI+ Security Compliance™', 'ZM', '2027-01-04', '2027-01-08', 'technical'),
    # Q3 South Africa
    mc('AI+ Sales™', 'ZA', '2026-10-07', '2026-10-09', 'professional'), mc('AI+ Marketing™', 'ZA', '2026-10-14', '2026-10-16', 'professional'), mc('AI+ Security Level 2™', 'ZA', '2026-10-19', '2026-10-23', 'technical'), mc('AI+ Customer Service™', 'ZA', '2026-11-04', '2026-11-06', 'professional'), mc('AI+ Product Manager™', 'ZA', '2026-11-11', '2026-11-13', 'professional'), mc('AI+ Security Level 3™', 'ZA', '2026-11-16', '2026-11-20', 'technical'), mc('AI+ Ethics™', 'ZA', '2026-12-02', '2026-12-04', 'professional'), mc('AI+ Writer™', 'ZA', '2026-12-07', '2026-12-09', 'professional'),
    # Q4 Regional - January 2027
    mc('AI+ Researcher™', 'ZW', '2027-01-04', '2027-01-06', 'professional'), mc('AI+ Researcher™', 'KE', '2027-01-11', '2027-01-13', 'professional'), mc('AI+ Chief AI Officer™', 'ZW', '2027-01-11', '2027-01-13', 'professional'), mc('AI+ Chief AI Officer™', 'KE', '2027-01-18', '2027-01-20', 'professional'), mc('AI+ Researcher™', 'ZM', '2027-01-18', '2027-01-20', 'professional'), mc('AI+ Network™', 'ZW', '2027-01-18', '2027-01-22', 'technical'), mc('AI+ Network™', 'KE', '2027-01-25', '2027-01-29', 'technical'), mc('AI+ Chief AI Officer™', 'ZM', '2027-01-25', '2027-01-27', 'professional'), mc('AI+ Network™', 'ZM', '2027-02-01', '2027-02-05', 'technical'),
    # February 2027
    mc('AI+ Government™', 'ZW', '2027-02-01', '2027-02-03', 'professional'), mc('AI+ Government™', 'KE', '2027-02-08', '2027-02-10', 'professional'), mc('AI+ Policy Maker™', 'ZW', '2027-02-08', '2027-02-10', 'professional'), mc('AI+ Policy Maker™', 'KE', '2027-02-15', '2027-02-17', 'professional'), mc('AI+ Government™', 'ZM', '2027-02-15', '2027-02-17', 'professional'), mc('AI+ Ethical Hacker™', 'ZW', '2027-02-15', '2027-02-19', 'technical'), mc('AI+ Ethical Hacker™', 'KE', '2027-02-22', '2027-02-26', 'technical'), mc('AI+ Policy Maker™', 'ZM', '2027-02-22', '2027-02-24', 'professional'), mc('AI+ Ethical Hacker™', 'ZM', '2027-03-01', '2027-03-05', 'technical'),
    # March 2027
    mc('AI+ Mining™', 'ZW', '2027-03-01', '2027-03-03', 'professional'), mc('AI+ Mining™', 'KE', '2027-03-08', '2027-03-10', 'professional'), mc('AI+ Telecommunications™', 'ZW', '2027-03-08', '2027-03-10', 'professional'), mc('AI+ Telecommunications™', 'KE', '2027-03-15', '2027-03-17', 'professional'), mc('AI+ Mining™', 'ZM', '2027-03-15', '2027-03-17', 'professional'), mc('Executive Introduction to RSAIF', 'ZW', '2027-03-15', '2027-03-19', 'technical'), mc('Executive Introduction to RSAIF', 'KE', '2027-03-22', '2027-03-26', 'technical'), mc('AI+ Telecommunications™', 'ZM', '2027-03-22', '2027-03-24', 'professional'), mc('Executive Introduction to RSAIF', 'ZM', '2027-03-29', '2027-04-02', 'technical'),
    # Q4 South Africa
    mc('AI+ Security Compliance™', 'ZA', '2027-01-11', '2027-01-15', 'technical'), mc('AI+ Researcher™', 'ZA', '2027-01-20', '2027-01-22', 'professional'), mc('AI+ Chief AI Officer™', 'ZA', '2027-01-20', '2027-01-22', 'professional'), mc('AI+ Network™', 'ZA', '2027-01-25', '2027-01-29', 'technical'), mc('AI+ Government™', 'ZA', '2027-02-03', '2027-02-05', 'professional'), mc('AI+ Policy Maker™', 'ZA', '2027-02-10', '2027-02-12', 'professional'), mc('AI+ Ethical Hacker™', 'ZA', '2027-02-15', '2027-02-19', 'technical'), mc('AI+ Mining™', 'ZA', '2027-03-03', '2027-03-05', 'professional'), mc('AI+ Telecommunications™', 'ZA', '2027-03-10', '2027-03-12', 'professional'), mc('Executive Introduction to RSAIF', 'ZA', '2027-03-15', '2027-03-19', 'technical'),
    # $5 Masterclass - Standalone promotional offering (same price for online and physical)
    {'title': 'AI+ Digital Literacy - $5 Masterclass', 'country_code': None, 'start_date': '2026-06-15', 'end_date': '2026-06-15', 'stream_type': 'professional', 'tier': 'basic', 'price_physical': TEST_PRICE, 'price_online': TEST_PRICE, 'is_featured': True},
]

def run():
    from django.db import connection
    print("=" * 80)
    print("🎓 MASTERCLASSES SCHEDULE 2026/2027")
    print("=" * 80)
    created = updated = skipped = 0
    created_ids = []
    FIELDS_TO_UPDATE = ['end_date', 'stream_type', 'price_physical', 'price_online', 'is_featured']
    for data in SCHEDULE:
        try:
            existing = Masterclass.objects.filter(title=data['title'], start_date=data['start_date'], country_code=data.get('country_code')).first()
            if existing:
                # Only update specific fields to avoid price column issue
                for k in FIELDS_TO_UPDATE:
                    if k in data and hasattr(existing, k):
                        setattr(existing, k, data[k])
                existing.save()
                updated += 1
                created_ids.append(existing.id)
                print(f"✅ UPDATED: {data['title']} ({data.get('country_code') or 'ALL'}) - {data['start_date']}")
            else:
                mc = Masterclass.objects.create(**data)
                created += 1
                created_ids.append(mc.id)
                print(f"✅ CREATED: {data['title']} ({data.get('country_code') or 'ALL'}) - {data['start_date']}")
        except Exception as e:
            skipped += 1
            print(f"❌ SKIPPED: {data.get('title')} - {e}")
    
    # Update legacy price column to match price_online
    if created_ids:
        with connection.cursor() as cursor:
            cursor.execute("UPDATE masterclasses_masterclass SET price = price_online WHERE id IN %s", [tuple(created_ids)])
            print(f"💰 Updated legacy price column for {len(created_ids)} records")
    
    print(f"\n{'='*80}\n📊 Created: {created} | Updated: {updated} | Skipped: {skipped} | Total: {created+updated}")
    print(f"💰 Professional: ${PROFESSIONAL_PHYSICAL}/{PROFESSIONAL_ONLINE} | Technical: ${TECHNICAL_PHYSICAL}/{TECHNICAL_ONLINE} | Test: ${TEST_PRICE}")
    print(f"🌍 ZW, KE, ZM, ZA | 📅 Apr 2026 - Mar 2027\n{'='*80}")

if __name__ == '__main__':
    run()
