#!/usr/bin/env python
"""
Population script for creating Learnership users and Masterclass enrollments
Creates:
- 10 Learnership users (1 for each of 10 learnerships)
- 20 Masterclass learners (3 individuals + 17 from companies in Zambia, Kenya, Zimbabwe)
"""

import os
import sys
import django
from datetime import datetime, timedelta
from decimal import Decimal
import random

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.core.models import UserProfile
from apps.courses.models import Course, Enrollment
from apps.payments.models import Payment, PaymentMethod

User = get_user_model()

# Company data for Zambia, Kenya, Zimbabwe
COMPANIES = [
    # Zambia
    {"name": "Zambia Digital Solutions Ltd", "country": "Zambia", "city": "Lusaka", "industry": "Technology"},
    {"name": "Lusaka Mining Corp", "country": "Zambia", "city": "Lusaka", "industry": "Mining"},
    {"name": "Kitwe Tech Hub", "country": "Zambia", "city": "Kitwe", "industry": "Technology"},
    {"name": "Ndola Financial Services", "country": "Zambia", "city": "Ndola", "industry": "Finance"},
    {"name": "Copperbelt Engineering", "country": "Zambia", "city": "Kitwe", "industry": "Engineering"},

    # Kenya
    {"name": "Nairobi AI Ventures", "country": "Kenya", "city": "Nairobi", "industry": "Technology"},
    {"name": "Mombasa Port Technologies", "country": "Kenya", "city": "Mombasa", "industry": "Logistics"},
    {"name": "Kisumu AgriTech Solutions", "country": "Kenya", "city": "Kisumu", "industry": "Agriculture"},
    {"name": "Nairobi FinTech Group", "country": "Kenya", "city": "Nairobi", "industry": "Finance"},
    {"name": "Kenya Blockchain Alliance", "country": "Kenya", "city": "Nairobi", "industry": "Technology"},

    # Zimbabwe
    {"name": "Harare Cyber Security Ltd", "country": "Zimbabwe", "city": "Harare", "industry": "Cybersecurity"},
    {"name": "Bulawayo Innovation Hub", "country": "Zimbabwe", "city": "Bulawayo", "industry": "Technology"},
    {"name": "Victoria Falls Tourism Tech", "country": "Zimbabwe", "city": "Victoria Falls", "industry": "Tourism"},
    {"name": "Mutare Mining Analytics", "country": "Zimbabwe", "city": "Mutare", "industry": "Mining"},
    {"name": "Zimbabwe AI Institute", "country": "Zimbabwe", "city": "Harare", "industry": "Education"},
]

# Learnership titles
LEARNERSHIPS = [
    "Data Science & AI Fundamentals NQF 5",
    "Blockchain Development NQF 6",
    "Cybersecurity Analyst NQF 5",
    "Cloud Computing Specialist NQF 6",
    "Full Stack Web Development NQF 5",
    "Mobile App Development NQF 6",
    "DevOps Engineer NQF 6",
    "Machine Learning Engineer NQF 7",
    "Network Security Specialist NQF 5",
    "Digital Marketing & Analytics NQF 5",
]

# Individual learner data
INDIVIDUAL_LEARNERS = [
    {"first_name": "Tendai", "last_name": "Moyo", "email": "tendai.moyo@gmail.com", "country": "Zimbabwe", "city": "Harare"},
    {"first_name": "Chileshe", "last_name": "Mwamba", "email": "chileshe.mwamba@gmail.com", "country": "Zambia", "city": "Lusaka"},
    {"first_name": "Wanjiru", "last_name": "Kamau", "email": "wanjiru.kamau@gmail.com", "country": "Kenya", "city": "Nairobi"},
]

def create_learnership_users():
    """Create 10 learnership users"""
    print("\n🎓 Creating Learnership Users...")
    learnership_users = []

    for idx, learnership in enumerate(LEARNERSHIPS, 1):
        email = f"learnership.{idx}@hosiacademy.com"
        username = f"learnership_user_{idx}"

        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'first_name': f"Learner",
                'last_name': f"{idx}",
                'is_active': True,
            }
        )

        if created:
            user.set_password('LearnerPass123!')
            user.save()

            # Create user profile
            UserProfile.objects.create(
                user=user,
                phone_number=f"+27{random.randint(600000000, 799999999)}",
                date_of_birth=datetime(1995 + idx, random.randint(1, 12), random.randint(1, 28)),
                country="South Africa",
                city="Johannesburg",
                address=f"{idx} Learnership Street, Fourways",
                bio=f"Enrolled in {learnership}",
            )

            print(f"  ✅ Created: {username} ({email}) - {learnership}")
            learnership_users.append(user)
        else:
            print(f"  ℹ️  Exists: {username}")
            learnership_users.append(user)

    return learnership_users


def create_masterclass_learners():
    """Create 20 masterclass learners (3 individual + 17 corporate)"""
    print("\n👥 Creating Masterclass Learners...")
    masterclass_learners = []

    # Create 3 individual learners
    print("\n  📋 Individual Learners:")
    for idx, learner_data in enumerate(INDIVIDUAL_LEARNERS, 1):
        email = learner_data['email']
        username = f"individual_{idx}"

        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'first_name': learner_data['first_name'],
                'last_name': learner_data['last_name'],
                'is_active': True,
            }
        )

        if created:
            user.set_password('IndividualPass123!')
            user.save()

            UserProfile.objects.create(
                user=user,
                phone_number=f"+{random.choice([260, 254, 263])}{random.randint(700000000, 799999999)}",
                date_of_birth=datetime(1990 + idx, random.randint(1, 12), random.randint(1, 28)),
                country=learner_data['country'],
                city=learner_data['city'],
                address=f"{idx} Main Street, {learner_data['city']}",
                bio=f"Individual learner from {learner_data['city']}, {learner_data['country']}",
            )

            print(f"    ✅ {learner_data['first_name']} {learner_data['last_name']} ({learner_data['country']})")
            masterclass_learners.append(user)
        else:
            print(f"    ℹ️  Exists: {learner_data['first_name']} {learner_data['last_name']}")
            masterclass_learners.append(user)

    # Create 17 corporate learners from companies
    print("\n  🏢 Corporate Learners:")
    companies_sample = random.sample(COMPANIES, 17)

    for idx, company in enumerate(companies_sample, 1):
        email = f"{company['name'].lower().replace(' ', '.')}.{idx}@company.com"
        username = f"corporate_{idx}"
        first_name = random.choice(['John', 'Jane', 'Michael', 'Sarah', 'David', 'Mary', 'James', 'Patricia'])
        last_name = random.choice(['Smith', 'Johnson', 'Williams', 'Jones', 'Brown', 'Davis', 'Miller', 'Wilson'])

        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'first_name': first_name,
                'last_name': last_name,
                'is_active': True,
            }
        )

        if created:
            user.set_password('CorporatePass123!')
            user.save()

            UserProfile.objects.create(
                user=user,
                phone_number=f"+{random.choice([260, 254, 263])}{random.randint(700000000, 799999999)}",
                date_of_birth=datetime(1985 + idx % 10, random.randint(1, 12), random.randint(1, 28)),
                country=company['country'],
                city=company['city'],
                address=f"{company['name']}, {company['city']}, {company['country']}",
                bio=f"Employee at {company['name']} - {company['industry']} sector",
                company_name=company['name'],
            )

            print(f"    ✅ {first_name} {last_name} - {company['name']} ({company['country']})")
            masterclass_learners.append(user)
        else:
            print(f"    ℹ️  Exists: {first_name} {last_name}")
            masterclass_learners.append(user)

    return masterclass_learners


def enroll_in_masterclasses(users):
    """Enroll users in masterclasses"""
    print("\n📚 Enrolling users in Masterclasses...")

    # Get masterclass courses (filter by type if you have it)
    masterclasses = Course.objects.filter(
        title__icontains='masterclass'
    )[:10]  # Get up to 10 masterclasses

    if not masterclasses:
        print("  ⚠️  No masterclasses found. Creating sample masterclasses...")
        # Create sample masterclasses if none exist
        masterclasses = create_sample_masterclasses()

    payment_methods = [
        PaymentMethod.MPESA,
        PaymentMethod.FLUTTERWAVE,
        PaymentMethod.PAYSTACK,
        PaymentMethod.CREDIT_CARD,
        PaymentMethod.BANK_TRANSFER,
    ]

    enrollments = []
    for user in users:
        # Enroll each user in 1-3 random masterclasses
        num_courses = random.randint(1, 3)
        selected_courses = random.sample(list(masterclasses), min(num_courses, len(masterclasses)))

        for course in selected_courses:
            enrollment, created = Enrollment.objects.get_or_create(
                user=user,
                course=course,
                defaults={
                    'enrolled_at': datetime.now() - timedelta(days=random.randint(1, 90)),
                    'progress': random.uniform(0, 75),
                    'status': random.choice(['active', 'active', 'active', 'completed']),
                }
            )

            if created:
                # Create payment record
                Payment.objects.create(
                    user=user,
                    course=course,
                    amount=Decimal(str(random.uniform(500, 2500))),
                    currency=random.choice(['ZAR', 'USD', 'KES', 'ZMW']),
                    payment_method=random.choice(payment_methods),
                    status='completed',
                    transaction_id=f"TXN-{random.randint(100000, 999999)}",
                    paid_at=enrollment.enrolled_at,
                )

                print(f"  ✅ {user.get_full_name()} enrolled in {course.title}")
                enrollments.append(enrollment)

    print(f"\n  📊 Total enrollments created: {len(enrollments)}")
    return enrollments


def create_sample_masterclasses():
    """Create sample masterclasses if none exist"""
    masterclass_titles = [
        "AI & Machine Learning Masterclass",
        "Blockchain for Business Masterclass",
        "Cybersecurity Leadership Masterclass",
        "Data Science Advanced Masterclass",
        "Cloud Architecture Masterclass",
        "DevOps & CI/CD Masterclass",
        "Full Stack Development Masterclass",
        "Mobile App Development Masterclass",
        "Digital Transformation Masterclass",
        "Agile Project Management Masterclass",
    ]

    masterclasses = []
    for title in masterclass_titles:
        course, created = Course.objects.get_or_create(
            title=title,
            defaults={
                'description': f"Professional {title} for career advancement",
                'duration_weeks': random.randint(4, 12),
                'level': random.choice(['intermediate', 'advanced']),
                'price': Decimal(str(random.uniform(1500, 5000))),
                'is_active': True,
            }
        )
        if created:
            print(f"    📘 Created: {title}")
        masterclasses.append(course)

    return masterclasses


def main():
    print("=" * 80)
    print("🚀 HOSI ACADEMY - LEARNER POPULATION SCRIPT")
    print("=" * 80)

    # Create learnership users
    learnership_users = create_learnership_users()

    # Create masterclass learners
    masterclass_learners = create_masterclass_learners()

    # Enroll masterclass learners
    enroll_in_masterclasses(masterclass_learners)

    print("\n" + "=" * 80)
    print("✅ POPULATION COMPLETE!")
    print("=" * 80)
    print(f"📊 Summary:")
    print(f"  - Learnership Users: {len(learnership_users)}")
    print(f"  - Masterclass Learners: {len(masterclass_learners)}")
    print(f"    • Individual: 3")
    print(f"    • Corporate: {len(masterclass_learners) - 3}")
    print(f"  - Companies represented: {len(set(COMPANIES))}")
    print(f"  - Countries: Zambia, Kenya, Zimbabwe, South Africa")
    print("=" * 80)


if __name__ == '__main__':
    main()
