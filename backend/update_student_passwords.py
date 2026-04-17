import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.users.models import User

# Get all students (role_id = 3) except Richard Masukume
students = User.objects.filter(role_id=3).exclude(id__in=[81, 90])

print(f"Found {students.count()} students to update\n")

for student in students:
    student.set_password('teststudent')
    student.save()
    name = student.name or student.username or 'No Name'
    print(f"✅ Updated: {name} ({student.email})")

print(f"\n✅ Successfully updated {students.count()} student passwords to 'teststudent'")
print("\nNote: Richard Masukume accounts (ID 81, 90) were NOT updated")
