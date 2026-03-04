import os, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')

import django
django.setup()

from apps.users.models import User

with open('user_report.txt', 'w', encoding='utf-8') as f:
    total = User.objects.count()
    f.write(f"Total users in database: {total}\n")

    masukumes = User.objects.filter(last_name__icontains='masukume')
    f.write(f"Users with last name 'Masukume': {masukumes.count()}\n")

    richards = User.objects.filter(first_name__icontains='richard')
    f.write(f"Users with first name 'Richard': {richards.count()}\n")
    for u in richards:
        f.write(f"  ID={u.id}, {u.first_name} {u.last_name}, email={u.email}, role_id={u.role_id}\n")

    name_match = User.objects.filter(name__icontains='masukume')
    f.write(f"Users with name containing 'masukume': {name_match.count()}\n")

    name_match2 = User.objects.filter(name__icontains='richard')
    f.write(f"Users with name containing 'richard': {name_match2.count()}\n")
    for u in name_match2:
        f.write(f"  ID={u.id}, name={u.name}, email={u.email}, role_id={u.role_id}\n")

    f.write(f"\nAll users (up to 30, newest first):\n")
    for u in User.objects.all().order_by('-date_joined')[:30]:
        role_label = {1: 'Admin', 2: 'Instructor', 3: 'Student'}.get(u.role_id, f'Unknown({u.role_id})')
        f.write(f"  ID={u.id}, name='{u.name}', email={u.email}, role={role_label}, active={u.is_active}, joined={u.date_joined}\n")

print("Report saved to user_report.txt")
