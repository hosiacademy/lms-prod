import os
import sys
sys.path.append(r'C:\Users\HosiTech\lms-monorepo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from apps.localization.models import Country, State, City

def check():
    countries = Country.objects.all()
    print(f"Total Countries: {countries.count()}")
    
    states = State.objects.all()
    print(f"Total States: {states.count()}")
    
    cities = City.objects.all()
    print(f"Total Cities: {cities.count()}")
    
    # Check South Africa specifically
    try:
        sa = Country.objects.get(code='ZA')
        print(f"\nCountry: {sa.name}")
        for state in sa.states.all():
            print(f"  State: {state.name}")
            for city in state.cities.all()[:3]:
                print(f"    City: {city.name}")
    except Exception as e:
        print(f"Error checking SA: {e}")

if __name__ == "__main__":
    check()
