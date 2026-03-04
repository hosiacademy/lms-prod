# apps/learnerships/management/commands/seed_learners_and_instructors.py
"""
Comprehensive data seeding command for Learnership system.
Creates:
- 10 unique learner accounts for EACH learnership programme (100 total learners)
- Complete enrollments with dummy payment processing
- 10 instructor accounts (one per learnership programme)
- Removes existing dummy/test data
"""
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from django.contrib.auth.hashers import make_password
from django.db.models.signals import post_save
from apps.users.models import User
from apps.learnerships.models import LearnershipProgramme, LearnershipEnrollment
from apps.payments.models import Order, Currency, PaymentStatus
from decimal import Decimal
import random
from datetime import datetime, timedelta


class Command(BaseCommand):
    help = 'Seed learnership data: 10 learners per programme, enrollments, payments, and 10 instructors'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clean',
            action='store_true',
            help='Remove existing dummy data before seeding'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('\n' + '='*70))
        self.stdout.write(self.style.SUCCESS('LEARNERSHIP DATA SEEDING'))
        self.stdout.write(self.style.SUCCESS('='*70 + '\n'))

        # Clean existing dummy data if requested
        if options['clean']:
            self._clean_dummy_data()

        # Disable AICerts sync signal to avoid errors during seeding
        try:
            from apps.aicerts_integration.signals import auto_create_aicerts_user
            post_save.disconnect(auto_create_aicerts_user, sender=User)
            signals_disconnected = True
            self.stdout.write(self.style.WARNING('Temporarily disabled AICerts sync signals\n'))
        except:
            signals_disconnected = False

        try:
            with transaction.atomic():
                # Step 1: Create 10 Instructors
                instructors = self._create_instructors()

                # Step 2: Get all learnership programmes
                programmes = list(LearnershipProgramme.objects.filter(active=True))

                if not programmes:
                    self.stdout.write(self.style.ERROR('No active learnership programmes found!'))
                    return

                self.stdout.write(self.style.SUCCESS(f'\nFound {len(programmes)} learnership programmes'))

                # Step 3: Create 10 learners for EACH programme
                total_learners = 0
                total_enrollments = 0
                total_payments = 0

                for idx, programme in enumerate(programmes):
                    # Assign one instructor to this programme
                    instructor = instructors[idx % len(instructors)]

                    self.stdout.write(self.style.WARNING(
                        f'\nProcessing: {programme.title} (ID: {programme.id})'
                    ))
                    self.stdout.write(f'   Instructor: {instructor.name}')
                
                    # Create 10 learners for this programme
                    learners_created = self._create_learners_for_programme(
                        programme, instructor, learner_count=10
                    )

                    total_learners += learners_created['learners']
                    total_enrollments += learners_created['enrollments']
                    total_payments += learners_created['payments']

                # Summary
                self.stdout.write(self.style.SUCCESS('\n' + '='*70))
                self.stdout.write(self.style.SUCCESS('SEEDING COMPLETE!'))
                self.stdout.write(self.style.SUCCESS('='*70))
                self.stdout.write(f'\nSummary:')
                self.stdout.write(f'   - Instructors created: {len(instructors)}')
                self.stdout.write(f'   - Learners created: {total_learners}')
                self.stdout.write(f'   - Enrollments created: {total_enrollments}')
                self.stdout.write(f'   - Payments processed: {total_payments}')
                self.stdout.write(f'   - Programmes seeded: {len(programmes)}')
                self.stdout.write(self.style.SUCCESS('\nAll learners are now visible in the Student/Learner portal!\n'))
        finally:
            # Re-enable signals
            if signals_disconnected:
                try:
                    from apps.aicerts_integration.signals import auto_create_aicerts_user
                    post_save.connect(auto_create_aicerts_user, sender=User)
                    self.stdout.write(self.style.WARNING('\nRe-enabled AICerts sync signals'))
                except:
                    pass

    def _clean_dummy_data(self):
        """Remove existing dummy data"""
        self.stdout.write(self.style.WARNING('\nCleaning existing dummy data...'))
        
        # Delete test users (excluding admins)
        dummy_users = User.objects.filter(
            email__contains='test',
            role_id__in=[2, 3]  # Instructors and Students only
        )
        dummy_count = dummy_users.count()
        dummy_users.delete()
        
        self.stdout.write(self.style.SUCCESS(f'   [OK] Removed {dummy_count} dummy users'))

    def _create_instructors(self):
        """Create 10 unique instructor accounts"""
        self.stdout.write(self.style.WARNING('\nCreating 10 Instructors...'))
        
        instructor_names = [
            ('Dr. Thabo', 'Mbeki', 'AI & Machine Learning Specialist'),
            ('Dr. Naledi', 'Kgosana', 'Deep Learning Expert'),
            ('Prof. Sipho', 'Dlamini', 'Cloud Computing Specialist'),
            ('Dr. Lerato', 'Mokoena', 'Data Science Lead'),
            ('Prof. Zanele', 'Nkosi', 'Cybersecurity Expert'),
            ('Dr. Mpho', 'Sekhaba', 'Robotics Specialist'),
            ('Dr. Thandiwe', 'Zulu', 'Computer Vision Expert'),
            ('Prof. Kagiso', 'Molefe', 'NLP Specialist'),
            ('Dr. Lindiwe', 'Ndlovu', 'Blockchain Expert'),
            ('Prof. Bongani', 'Mthembu', 'Quality Assurance Lead'),
        ]
        
        instructors = []
        for idx, (first_name, last_name, headline) in enumerate(instructor_names, 1):
            username = f'instructor_{last_name.lower()}_{idx}'
            email = f'{username}@hosiacademy.co.za'
            
            instructor, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': username,
                    'first_name': first_name,
                    'last_name': last_name,
                    'name': f'{first_name} {last_name}',
                    'role_id': 2,  # Instructor role
                    'headline': headline,
                    'password': make_password('Instructor@2026'),
                    'is_active': True,
                    'email_verify': '1',
                    'email_verified_at': timezone.now(),
                    'phone': f'+27 11 {random.randint(100, 999)} {random.randint(1000, 9999)}',
                    'city': 'Johannesburg',
                    'country': 'South Africa',
                    'about': f'{headline} with extensive experience in training and mentoring students.',
                }
            )
            
            instructors.append(instructor)
            
            if created:
                self.stdout.write(f'   [+] Created: {instructor.name} ({instructor.email})')
            else:
                self.stdout.write(f'   [~] Exists: {instructor.name} ({instructor.email})')
        
        return instructors

    def _create_learners_for_programme(self, programme, instructor, learner_count=10):
        """Create learners and enroll them in a programme with payment"""
        
        # South African names for realistic data
        first_names = [
            'Thabo', 'Sipho', 'Kagiso', 'Lerato', 'Mpho',
            'Naledi', 'Zanele', 'Thandiwe', 'Lindiwe', 'Nomsa',
            'Bongani', 'Mandla', 'Sello', 'Tumi', 'Karabo',
            'Ntokozo', 'Simphiwe', 'Refilwe', 'Katlego', 'Palesa'
        ]
        last_names = [
            'Dlamini', 'Khumalo', 'Nkosi', 'Zulu', 'Mbatha',
            'Ndlovu', 'Mthembu', 'Mokoena', 'Molefe', 'Mahlangu',
            'Radebe', 'Cele', 'Naidoo', 'Pillay', 'Reddy'
        ]
        
        cities = ['Johannesburg', 'Cape Town', 'Durban', 'Pretoria', 'Port Elizabeth']
        
        learners_created = 0
        enrollments_created = 0
        payments_created = 0
        
        for i in range(learner_count):
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            
            # Create unique email
            email = f'{first_name.lower()}.{last_name.lower()}.{programme.id}.{i+1}@learner.hosiacademy.co.za'
            username = f'learner_{first_name.lower()}_{last_name.lower()}_{programme.id}_{i+1}'
            
            # Create learner
            learner, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': username,
                    'first_name': first_name,
                    'last_name': last_name,
                    'name': f'{first_name} {last_name}',
                    'role_id': 3,  # Student role
                    'password': make_password('Learner@2026'),
                    'is_active': True,
                    'email_verify': '1',
                    'email_verified_at': timezone.now(),
                    'phone': f'+27 {random.randint(10, 99)} {random.randint(100, 999)} {random.randint(1000, 9999)}',
                    'city': random.choice(cities),
                    'country': 'South Africa',
                    'dob': f'{random.randint(1990, 2005)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}',
                    'idnumber': f'{random.randint(1000000000, 9999999999)}',
                }
            )
            
            if created:
                learners_created += 1
            
            # Create enrollment
            enrollment, enrollment_created = LearnershipEnrollment.objects.get_or_create(
                user=learner,
                programme=programme,
                enrollment_type='individual',
                defaults={
                    'status': 'confirmed',  # Already confirmed (payment processed)
                    'enrollment_date': timezone.now() - timedelta(days=random.randint(1, 30)),
                    'confirmed_date': timezone.now(),
                }
            )
            
            if enrollment_created:
                enrollments_created += 1
                
                # Create payment (dummy payment processed)
                amount = Decimal(str(programme.cost_usd)) if hasattr(programme, 'cost_usd') and programme.cost_usd else Decimal('5000.00')
                
                order, order_created = Order.objects.get_or_create(
                    tracking=f'ORD-{programme.id}-{learner.id}-{random.randint(1000, 9999)}',
                    defaults={
                        'user': learner,
                        'amount': amount,
                        'currency': Currency.ZAR,
                        'status': 'completed',  # Payment completed
                        'payment_method': 'dummy_payment',
                        'metadata': {
                            'enrollment_id': enrollment.id,
                            'programme_id': programme.id,
                            'programme_title': programme.title,
                            'payment_note': 'Dummy payment for seeding',
                            'instructor_id': instructor.id,
                            'instructor_name': instructor.name,
                        },
                        'created_at': timezone.now() - timedelta(days=random.randint(1, 30)),
                    }
                )
                
                if order_created:
                    payments_created += 1
        
        self.stdout.write(f'   [OK] Learners: {learners_created}, Enrollments: {enrollments_created}, Payments: {payments_created}')
        
        return {
            'learners': learners_created,
            'enrollments': enrollments_created,
            'payments': payments_created
        }
