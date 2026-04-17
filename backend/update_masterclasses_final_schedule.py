#!/usr/bin/env python
"""
HOSI ACADEMY — AICerts® Masterclass Calendar 2026/2027
Kenya · Zimbabwe · Zambia · Starting 11 May 2026
Same certification per month across all countries

Run: docker exec lms-prod-backend-1 python update_masterclasses_final_schedule.py
"""

import os, sys
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from datetime import date
from apps.masterclasses.models import Masterclass

# ─── Pricing ───
PROFESSIONAL_PHYSICAL = 700.00
PROFESSIONAL_ONLINE = 500.00
TECHNICAL_PHYSICAL = 1100.00
TECHNICAL_ONLINE = 750.00

# ─── Country codes ───
KE = 'KE'   # Kenya
ZW = 'ZW'   # Zimbabwe
ZM = 'ZM'   # Zambia

def mc(title, country, start, end, stream, city=None):
    """Helper to create masterclass dict with correct pricing."""
    if stream == 'professional':
        pp, po = PROFESSIONAL_PHYSICAL, PROFESSIONAL_ONLINE
    else:
        pp, po = TECHNICAL_PHYSICAL, TECHNICAL_ONLINE
    d = {
        'title': title,
        'country_code': country,
        'country_name': dict(Masterclass._meta.get_field('country_code').choices).get(country, country),
        'start_date': start,
        'end_date': end,
        'stream_type': stream,
        'price_physical': pp,
        'price_online': po,
        'currency': 'USD',
        'status': 'scheduled',
        'max_participants': 35,
    }
    if city:
        d['city'] = city
    return d

# ═══════════════════════════════════════════════════════════
# COMPLETE SCHEDULE — Q1 2026 through Q4 2027
# ═══════════════════════════════════════════════════════════
SCHEDULE = [
    # ──────────────────────────────────────────────────────
    # Q1 2026 (May – July)
    # 1 Professional + 1 Technical per country
    # ──────────────────────────────────────────────────────

    # ── MAY 2026 ──
    mc('AI+ Finance™', KE, date(2026, 5, 11), date(2026, 5, 13), 'professional'),
    mc('AI+ Finance™', ZW, date(2026, 5, 18), date(2026, 5, 20), 'professional'),
    mc('AI+ Developer™', KE, date(2026, 5, 18), date(2026, 5, 22), 'technical'),
    mc('AI+ Developer™', ZW, date(2026, 5, 25), date(2026, 5, 29), 'technical'),
    mc('AI+ Finance™', ZM, date(2026, 5, 25), date(2026, 5, 27), 'professional'),

    # ── JUNE 2026 ──
    mc('AI+ Human Resources™', ZW, date(2026, 6, 6), date(2026, 6, 8), 'professional'),
    mc('AI+ Developer™', ZM, date(2026, 6, 1), date(2026, 6, 5), 'technical'),
    mc('AI+ Human Resources™', KE, date(2026, 5, 30), date(2026, 6, 1), 'professional'),
    mc('AI+ Engineer™', ZW, date(2026, 6, 13), date(2026, 6, 17), 'technical'),
    mc('AI+ Engineer™', KE, date(2026, 6, 6), date(2026, 6, 10), 'technical'),
    mc('AI+ Human Resources™', ZM, date(2026, 6, 13), date(2026, 6, 15), 'professional'),
    mc('AI+ Engineer™', ZM, date(2026, 6, 20), date(2026, 6, 24), 'technical'),

    # ── JULY 2026 ──
    mc('AI+ Supply Chain™', ZW, date(2026, 7, 4), date(2026, 7, 6), 'professional'),
    mc('AI+ Supply Chain™', KE, date(2026, 6, 27), date(2026, 6, 29), 'professional'),
    mc('AI+ Vibe Coder™', ZW, date(2026, 7, 11), date(2026, 7, 15), 'technical'),
    mc('AI+ Vibe Coder™', KE, date(2026, 7, 4), date(2026, 7, 8), 'technical'),
    mc('AI+ Supply Chain™', ZM, date(2026, 7, 11), date(2026, 7, 13), 'professional'),
    mc('AI+ Vibe Coder™', ZM, date(2026, 7, 18), date(2026, 7, 22), 'technical'),

    # ──────────────────────────────────────────────────────
    # Q2 2026 (August – October)
    # 2 Professional + 1 Technical per country
    # ──────────────────────────────────────────────────────

    # ── AUGUST 2026 ──
    mc('AI+ Project Manager™', KE, date(2026, 8, 1), date(2026, 8, 3), 'professional'),
    mc('AI+ Project Manager™', ZW, date(2026, 8, 8), date(2026, 8, 10), 'professional'),
    mc('AI+ Project Management Practitioner™', KE, date(2026, 8, 8), date(2026, 8, 10), 'professional'),
    mc('AI+ Project Management Practitioner™', ZW, date(2026, 8, 15), date(2026, 8, 17), 'professional'),
    mc('AI+ Project Manager™', ZM, date(2026, 8, 15), date(2026, 8, 17), 'professional'),
    mc('AI+ Prompt Engineer Level 2™', KE, date(2026, 8, 15), date(2026, 8, 19), 'technical'),
    mc('AI+ Prompt Engineer Level 2™', ZW, date(2026, 8, 22), date(2026, 8, 26), 'technical'),
    mc('AI+ Project Management Practitioner™', ZM, date(2026, 8, 22), date(2026, 8, 24), 'professional'),
    mc('AI+ Prompt Engineer Level 2™', ZM, date(2026, 8, 29), date(2026, 9, 2), 'technical'),

    # ── SEPTEMBER 2026 ──
    mc('AI+ Agile Project Management Fundamentals™', KE, date(2026, 8, 29), date(2026, 8, 31), 'professional'),
    mc('AI+ Agile Project Management Fundamentals™', ZW, date(2026, 9, 5), date(2026, 9, 7), 'professional'),
    mc('AI+ Program Director – Practitioner™', KE, date(2026, 9, 5), date(2026, 9, 7), 'professional'),
    mc('AI+ Program Director – Practitioner™', ZW, date(2026, 9, 12), date(2026, 9, 14), 'professional'),
    mc('AI+ Agile Project Management Fundamentals™', ZM, date(2026, 9, 12), date(2026, 9, 14), 'professional'),
    mc('AI+ Context Engineering™', KE, date(2026, 9, 12), date(2026, 9, 16), 'technical'),
    mc('AI+ Context Engineering™', ZW, date(2026, 9, 19), date(2026, 9, 23), 'technical'),
    mc('AI+ Program Director – Practitioner™', ZM, date(2026, 9, 19), date(2026, 9, 21), 'professional'),
    mc('AI+ Context Engineering™', ZM, date(2026, 9, 26), date(2026, 9, 30), 'technical'),

    # ── OCTOBER 2026 ──
    mc('AI+ Legal™', KE, date(2026, 10, 3), date(2026, 10, 5), 'professional'),
    mc('AI+ Legal™', ZW, date(2026, 10, 10), date(2026, 10, 12), 'professional'),
    mc('AI+ Real Estate™', KE, date(2026, 10, 10), date(2026, 10, 12), 'professional'),
    mc('AI+ Real Estate™', ZW, date(2026, 10, 17), date(2026, 10, 19), 'professional'),
    mc('AI+ Legal™', ZM, date(2026, 10, 17), date(2026, 10, 19), 'professional'),
    mc('AI+ Security Level 1™', KE, date(2026, 10, 17), date(2026, 10, 21), 'technical'),
    mc('AI+ Security Level 1™', ZW, date(2026, 10, 24), date(2026, 10, 28), 'technical'),
    mc('AI+ Real Estate™', ZM, date(2026, 10, 24), date(2026, 10, 26), 'professional'),
    mc('AI+ Security Level 1™', ZM, date(2026, 10, 31), date(2026, 11, 4), 'technical'),

    # ──────────────────────────────────────────────────────
    # Q3 2026 (November – January)
    # 2 Professional + 1 Technical per country
    # ──────────────────────────────────────────────────────

    # ── NOVEMBER 2026 ──
    mc('AI+ Sales™', KE, date(2026, 10, 31), date(2026, 11, 2), 'professional'),
    mc('AI+ Sales™', ZW, date(2026, 11, 7), date(2026, 11, 9), 'professional'),
    mc('AI+ Marketing™', KE, date(2026, 11, 7), date(2026, 11, 9), 'professional'),
    mc('AI+ Marketing™', ZW, date(2026, 11, 14), date(2026, 11, 16), 'professional'),
    mc('AI+ Sales™', ZM, date(2026, 11, 14), date(2026, 11, 16), 'professional'),
    mc('AI+ Security Level 2™', KE, date(2026, 11, 14), date(2026, 11, 18), 'technical'),
    mc('AI+ Security Level 2™', ZW, date(2026, 11, 21), date(2026, 11, 25), 'technical'),
    mc('AI+ Marketing™', ZM, date(2026, 11, 21), date(2026, 11, 23), 'professional'),
    mc('AI+ Security Level 2™', ZM, date(2026, 11, 28), date(2026, 12, 2), 'technical'),

    # ── DECEMBER 2026 ──
    mc('AI+ Customer Service™', KE, date(2026, 11, 28), date(2026, 11, 30), 'professional'),
    mc('AI+ Customer Service™', ZW, date(2026, 12, 5), date(2026, 12, 7), 'professional'),
    mc('AI+ Product Manager™', KE, date(2026, 12, 5), date(2026, 12, 7), 'professional'),
    mc('AI+ Product Manager™', ZW, date(2026, 12, 12), date(2026, 12, 14), 'professional'),
    mc('AI+ Customer Service™', ZM, date(2026, 12, 12), date(2026, 12, 14), 'professional'),
    mc('AI+ Security Level 3™', KE, date(2026, 12, 12), date(2026, 12, 16), 'technical'),
    mc('AI+ Security Level 3™', ZW, date(2026, 12, 19), date(2026, 12, 23), 'technical'),
    mc('AI+ Product Manager™', ZM, date(2026, 12, 19), date(2026, 12, 21), 'professional'),
    mc('AI+ Security Level 3™', ZM, date(2026, 12, 26), date(2026, 12, 30), 'technical'),

    # ── JANUARY 2027 ──
    mc('AI+ Ethics™', KE, date(2027, 1, 2), date(2027, 1, 4), 'professional'),
    mc('AI+ Ethics™', ZW, date(2027, 1, 9), date(2027, 1, 11), 'professional'),
    mc('AI+ Writer™', KE, date(2027, 1, 9), date(2027, 1, 11), 'professional'),
    mc('AI+ Writer™', ZW, date(2027, 1, 16), date(2027, 1, 18), 'professional'),
    mc('AI+ Ethics™', ZM, date(2027, 1, 16), date(2027, 1, 18), 'professional'),
    mc('AI+ Security Compliance™', KE, date(2027, 1, 16), date(2027, 1, 20), 'technical'),
    mc('AI+ Security Compliance™', ZW, date(2027, 1, 23), date(2027, 1, 27), 'technical'),
    mc('AI+ Writer™', ZM, date(2027, 1, 23), date(2027, 1, 25), 'professional'),
    mc('AI+ Security Compliance™', ZM, date(2027, 1, 30), date(2027, 2, 3), 'technical'),

    # ──────────────────────────────────────────────────────
    # Q4 2027/2028 (February – April)
    # 2 Professional + 1 Technical per country
    # ──────────────────────────────────────────────────────

    # ── FEBRUARY 2027 ──
    mc('AI+ Researcher™', KE, date(2027, 1, 30), date(2027, 2, 1), 'professional'),
    mc('AI+ Researcher™', ZW, date(2027, 2, 6), date(2027, 2, 8), 'professional'),
    mc('AI+ Chief AI Officer™', KE, date(2027, 2, 6), date(2027, 2, 8), 'professional'),
    mc('AI+ Chief AI Officer™', ZW, date(2027, 2, 13), date(2027, 2, 15), 'professional'),
    mc('AI+ Researcher™', ZM, date(2027, 2, 13), date(2027, 2, 15), 'professional'),
    mc('AI+ Network™', KE, date(2027, 2, 13), date(2027, 2, 17), 'technical'),
    mc('AI+ Network™', ZW, date(2027, 2, 20), date(2027, 2, 24), 'technical'),
    mc('AI+ Chief AI Officer™', ZM, date(2027, 2, 20), date(2027, 2, 22), 'professional'),
    mc('AI+ Network™', ZM, date(2027, 2, 27), date(2027, 3, 3), 'technical'),

    # ── MARCH 2027 ──
    mc('AI+ Government™', KE, date(2027, 2, 27), date(2027, 3, 1), 'professional'),
    mc('AI+ Government™', ZW, date(2027, 3, 6), date(2027, 3, 8), 'professional'),
    mc('AI+ Policy Maker™', KE, date(2027, 3, 6), date(2027, 3, 8), 'professional'),
    mc('AI+ Policy Maker™', ZW, date(2027, 3, 13), date(2027, 3, 15), 'professional'),
    mc('AI+ Government™', ZM, date(2027, 3, 13), date(2027, 3, 15), 'professional'),
    mc('AI+ Ethical Hacker™', KE, date(2027, 3, 13), date(2027, 3, 17), 'technical'),
    mc('AI+ Ethical Hacker™', ZW, date(2027, 3, 20), date(2027, 3, 24), 'technical'),
    mc('AI+ Policy Maker™', ZM, date(2027, 3, 20), date(2027, 3, 22), 'professional'),
    mc('AI+ Ethical Hacker™', ZM, date(2027, 3, 27), date(2027, 3, 31), 'technical'),

    # ── APRIL 2027 ──
    mc('AI+ Mining™', KE, date(2027, 3, 27), date(2027, 3, 29), 'professional'),
    mc('AI+ Mining™', ZW, date(2027, 4, 3), date(2027, 4, 5), 'professional'),
    mc('AI+ Telecommunications™', KE, date(2027, 4, 3), date(2027, 4, 5), 'professional'),
    mc('AI+ Telecommunications™', ZW, date(2027, 4, 10), date(2027, 4, 12), 'professional'),
    mc('AI+ Mining™', ZM, date(2027, 4, 10), date(2027, 4, 12), 'professional'),
    mc('Executive Introduction to RSAIF', KE, date(2027, 4, 10), date(2027, 4, 14), 'technical'),
    mc('Executive Introduction to RSAIF', ZW, date(2027, 4, 17), date(2027, 4, 21), 'technical'),
    mc('AI+ Telecommunications™', ZM, date(2027, 4, 17), date(2027, 4, 19), 'professional'),
    mc('Executive Introduction to RSAIF', ZM, date(2027, 4, 24), date(2027, 4, 28), 'technical'),
]

# ─── Slug generator ───
import re
from django.utils.text import slugify

def make_slug(title, country_code, start_date):
    """Create a unique slug from title + country + date."""
    base = slugify(title).replace('™', '').rstrip('-')
    country = country_code.lower() if country_code else 'global'
    d = start_date.strftime('%Y%m%d')
    return f"{base}-{country}-{d}"

# ─── Run ───
def run():
    from django.db import connection

    print("=" * 90)
    print("🎓  HOSI ACADEMY — AICerts® Masterclass Calendar 2026/2027")
    print("    Kenya · Zimbabwe · Zambia · Starting 11 May 2026")
    print("=" * 90)

    created = 0
    updated = 0
    skipped = 0
    errors = 0

    for data in SCHEDULE:
        slug = make_slug(data['title'], data['country_code'], data['start_date'])
        data['slug'] = slug

        try:
            existing = Masterclass.objects.filter(slug=slug).first()

            if existing:
                # Update existing
                for k, v in data.items():
                    if k != 'slug' and hasattr(existing, k):
                        setattr(existing, k, v)
                existing.save(update_fields=list(data.keys()) + ['updated_at'])
                updated += 1
                flag = "🔄 UPDATED"
            else:
                Masterclass.objects.create(**data)
                created += 1
                flag = "✅ CREATED"

            country = data.get('country_code') or 'ALL'
            sd = data['start_date'].strftime('%d %b %Y')
            ed = data['end_date'].strftime('%d %b %Y')
            stream = data['stream_type'][:4].upper()
            print(f"  {flag}  [{country}] {data['title']}  {sd} → {ed}  ({stream})")

        except Exception as e:
            errors += 1
            print(f"  ❌ ERROR   [{data.get('country_code')}] {data['title']}  {data['start_date']} — {e}")

    # Fix legacy price column
    all_ids = list(Masterclass.objects.values_list('id', flat=True))
    if all_ids:
        with connection.cursor() as cursor:
            cursor.execute(
                "UPDATE masterclasses_masterclass SET price = price_online WHERE id = ANY(%s)",
                [all_ids]
            )

    print()
    print("=" * 90)
    print(f"📊  Created: {created}  |  Updated: {updated}  |  Errors: {errors}  |  Total: {created + updated}")
    print(f"💰  Professional: ${PROFESSIONAL_PHYSICAL} physical / ${PROFESSIONAL_ONLINE} online")
    print(f"    Technical:    ${TECHNICAL_PHYSICAL} physical / ${TECHNICAL_ONLINE} online")
    print(f"🌍  Countries: Kenya (KE), Zimbabwe (ZW), Zambia (ZM)")
    print(f"📅  Period: May 2026 — April 2027")
    print("=" * 90)

if __name__ == '__main__':
    run()
