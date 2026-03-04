import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

from apps.users.models import User
from apps.facilitators.models import FacilitatorProfile

def create_instructor(name, email, headline, specialization, about):
    # 1. Create User
    username = email.split('@')[0]
    user, created = User.objects.get_or_create(
        email=email,
        defaults={
            'username': username,
            'name': name,
            'role_id': 2, # Instructor
            'is_aicerts_instructor': True,
            'headline': headline,
            'about': about,
            'is_active': True,
        }
    )
    
    if not created:
        user.name = name
        user.role_id = 2
        user.is_aicerts_instructor = True
        user.headline = headline
        user.about = about
        user.save()
        print(f"Updated user: {name}")
    else:
        print(f"Created user: {name}")
        # Set a dummy password for now since we are in dev
        user.set_password('Instructor@123')
        user.save()

    # 2. Create Facilitator Profile
    profile, p_created = FacilitatorProfile.objects.get_or_create(
        user=user,
        defaults={
            'specialization': specialization,
            'is_active': True,
            'is_available': True,
            'facilitator_type': 'trainer',
            'years_experience': 10,
            'department': 'AI Certs'
        }
    )
    
    if not p_created:
        profile.specialization = specialization
        profile.department = 'AI Certs'
        profile.is_active = True
        profile.is_available = True
        profile.save()
        print(f"Updated profile: {name}")
    else:
        print(f"Created profile: {name}")

# Instructor 1: Takawira Mazando
create_instructor(
    name="Takawira Mazando",
    email="takawira.mazando@hosiacademy.co.za",
    headline="Lead AI Architect & Certified AI Professional",
    specialization="Artificial Intelligence, Generative AI, Neural Networks",
    about="Takawira is a veteran AI architect with over 15 years of experience in deploying enterprise-grade AI solutions. As a lead instructor for AI Certs, he focuses on bridging the gap between theoretical AI and industrial application."
)

# Instructor 2: Rechard Masukume
create_instructor(
    name="Rechard Masukume",
    email="rechard.masukume@hosiacademy.co.za",
    headline="Senior Data Scientist & Machine Learning Specialist",
    specialization="Machine Learning, Predictive Analytics, Big Data",
    about="Rechard specializes in deep learning and predictive modeling. He has been instrumental in training hundreds of engineers in machine learning workflows and is a recognized expert in the AI Certs certification pathways."
)

# Instructor 3: Sam Mokoena
create_instructor(
    name="Sam Mokoena",
    email="sam.mokoena@hosiacademy.co.za",
    headline="AI Ethics Consultant & Certified AI Trainer",
    specialization="AI Ethics, Responsible AI, Data Governance",
    about="Sam brings a critical perspective to AI development, focusing on Ethics and Governance. He leads the Responsible AI modules in the AI Certs curriculum, ensuring that future AI professionals build with integrity."
)

print("Done populating instructors.")
