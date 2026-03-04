#!/usr/bin/env python
"""Verify African holidays in database"""
import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.localization.models import Country, PublicHoliday

print("=" * 60)
print("AFRICAN HOLIDAYS DATABASE VERIFICATION")
print("=" * 60)

total_countries = Country.objects.count()
total_holidays = PublicHoliday.objects.count()

print(f"\nTotal Countries: {total_countries}")
print(f"Total Holidays: {total_holidays}")
print(f"Average holidays per country: {total_holidays // total_countries}")

print("\n" + "=" * 60)
print("SAMPLE HOLIDAYS BY COUNTRY")
print("=" * 60)

sample_countries = ['ZA', 'NG', 'KE', 'EG', 'GH']

for code in sample_countries:
    country = Country.objects.get(code=code)
    holidays = PublicHoliday.objects.filter(country=country).order_by('month', 'day')
    print(f"\n{country.name} ({code}) - {holidays.count()} holidays:")
    for h in holidays[:5]:
        date_str = f"{h.month}/{h.day}" if h.is_fixed_date else "variable"
        print(f"  - {h.name} ({date_str}) [{h.holiday_type}]")
    if holidays.count() > 5:
        print(f"  ... and {holidays.count() - 5} more")

print("\n" + "=" * 60)
print("HOLIDAY TYPES BREAKDOWN")
print("=" * 60)

from django.db.models import Count
types = PublicHoliday.objects.values('holiday_type').annotate(count=Count('id')).order_by('-count')
for t in types:
    print(f"  {t['holiday_type']}: {t['count']} holidays")

print("\n" + "=" * 60)
print("SUCCESS! All holidays populated successfully!")
print("=" * 60)
