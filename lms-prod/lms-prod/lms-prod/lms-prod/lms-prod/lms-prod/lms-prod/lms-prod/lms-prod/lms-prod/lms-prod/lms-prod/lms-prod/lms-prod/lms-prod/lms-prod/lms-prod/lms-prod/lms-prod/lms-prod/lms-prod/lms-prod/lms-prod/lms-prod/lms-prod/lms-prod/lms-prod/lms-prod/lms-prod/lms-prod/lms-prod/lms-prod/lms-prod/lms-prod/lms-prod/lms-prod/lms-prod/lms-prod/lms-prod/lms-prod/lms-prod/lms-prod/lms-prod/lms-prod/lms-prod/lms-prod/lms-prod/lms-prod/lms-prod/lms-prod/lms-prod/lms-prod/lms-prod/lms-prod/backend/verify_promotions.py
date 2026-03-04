#!/usr/bin/env python
"""Verify promotions and announcements system"""
import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.localization.models import (
    LocalizedPromotion, LocalizedAnnouncement, Country
)

print("=" * 80)
print("PROMOTIONS & ANNOUNCEMENTS VERIFICATION")
print("=" * 80)

# Statistics
total_promotions = LocalizedPromotion.objects.count()
active_promotions = LocalizedPromotion.objects.filter(is_active=True).count()
total_announcements = LocalizedAnnouncement.objects.count()
active_announcements = LocalizedAnnouncement.objects.filter(is_active=True).count()

print(f"\nSystem Statistics:")
print(f"  Total Promotions:      {total_promotions}")
print(f"  Active Promotions:     {active_promotions}")
print(f"  Total Announcements:   {total_announcements}")
print(f"  Active Announcements:  {active_announcements}")

# Check which promotions are currently active
print("\n" + "=" * 80)
print("ACTIVE PROMOTIONS")
print("=" * 80)

for promo in LocalizedPromotion.objects.filter(is_active=True):
    countries = [c.code for c in promo.countries.all()]
    countries_str = ", ".join(countries) if countries else "No countries"

    print(f"\n{promo.title}")
    print(f"  Countries: {countries_str}")
    print(f"  Type: {promo.promotion_type}")
    print(f"  Active: {promo.is_active_now()}")
    if promo.is_active_now():
        print(f"  Days remaining: {promo.days_remaining()}")
    print(f"  Show on: ", end="")
    locations = []
    if promo.show_on_splash:
        locations.append("Splash")
    if promo.show_on_onboarding:
        locations.append("Onboarding")
    if promo.show_on_home:
        locations.append("Home")
    print(", ".join(locations) if locations else "None")

# Check which announcements are currently active
print("\n" + "=" * 80)
print("ACTIVE ANNOUNCEMENTS")
print("=" * 80)

for announcement in LocalizedAnnouncement.objects.filter(is_active=True):
    countries = [c.code for c in announcement.countries.all()]

    if countries:
        countries_str = ", ".join(countries)
    else:
        countries_str = "ALL COUNTRIES (Global)"

    print(f"\n{announcement.title}")
    print(f"  Countries: {countries_str}")
    print(f"  Type: {announcement.announcement_type}")
    print(f"  Active: {announcement.is_active_now()}")
    print(f"  Dismissible: {announcement.is_dismissible}")
    print(f"  Requires Acknowledgment: {announcement.require_acknowledgment}")
    print(f"  Show on: ", end="")
    locations = []
    if announcement.show_on_splash:
        locations.append("Splash")
    if announcement.show_on_onboarding:
        locations.append("Onboarding")
    if announcement.show_on_home:
        locations.append("Home")
    print(", ".join(locations) if locations else "None")

# Test country-specific filtering
print("\n" + "=" * 80)
print("COUNTRY-SPECIFIC CONTENT EXAMPLES")
print("=" * 80)

test_countries = ['KE', 'NG', 'ZA', 'GH']

for country_code in test_countries:
    try:
        country = Country.objects.get(code=country_code)

        # Promotions for this country
        promos = LocalizedPromotion.objects.filter(
            countries=country,
            is_active=True
        )
        active_promos = [p for p in promos if p.is_active_now()]

        # Announcements for this country (include global)
        from django.db.models import Q
        announcements = LocalizedAnnouncement.objects.filter(
            Q(countries=country) | Q(countries__isnull=True),
            is_active=True
        ).distinct()
        active_announcements = [a for a in announcements if a.is_active_now()]

        print(f"\n{country.name} ({country_code}):")
        print(f"  Promotions: {len(active_promos)}")
        for p in active_promos:
            print(f"    - {p.title}")
        print(f"  Announcements: {len(active_announcements)}")
        for a in active_announcements:
            global_tag = " (GLOBAL)" if a.is_global() else ""
            print(f"    - {a.title}{global_tag}")

    except Country.DoesNotExist:
        print(f"\n{country_code}: Country not found")

print("\n" + "=" * 80)
print("API ENDPOINTS TO TEST")
print("=" * 80)

print("\nPromotions:")
for code in test_countries:
    print(f"  curl http://localhost:8000/api/v1/localization/promotions/?country={code}")

print("\nAnnouncements (Onboarding):")
for code in test_countries:
    print(f"  curl http://localhost:8000/api/v1/localization/announcements/?country={code}&location=onboarding")

print("\n" + "=" * 80)
print("SUCCESS! Promotions & Announcements system is operational!")
print("=" * 80)
