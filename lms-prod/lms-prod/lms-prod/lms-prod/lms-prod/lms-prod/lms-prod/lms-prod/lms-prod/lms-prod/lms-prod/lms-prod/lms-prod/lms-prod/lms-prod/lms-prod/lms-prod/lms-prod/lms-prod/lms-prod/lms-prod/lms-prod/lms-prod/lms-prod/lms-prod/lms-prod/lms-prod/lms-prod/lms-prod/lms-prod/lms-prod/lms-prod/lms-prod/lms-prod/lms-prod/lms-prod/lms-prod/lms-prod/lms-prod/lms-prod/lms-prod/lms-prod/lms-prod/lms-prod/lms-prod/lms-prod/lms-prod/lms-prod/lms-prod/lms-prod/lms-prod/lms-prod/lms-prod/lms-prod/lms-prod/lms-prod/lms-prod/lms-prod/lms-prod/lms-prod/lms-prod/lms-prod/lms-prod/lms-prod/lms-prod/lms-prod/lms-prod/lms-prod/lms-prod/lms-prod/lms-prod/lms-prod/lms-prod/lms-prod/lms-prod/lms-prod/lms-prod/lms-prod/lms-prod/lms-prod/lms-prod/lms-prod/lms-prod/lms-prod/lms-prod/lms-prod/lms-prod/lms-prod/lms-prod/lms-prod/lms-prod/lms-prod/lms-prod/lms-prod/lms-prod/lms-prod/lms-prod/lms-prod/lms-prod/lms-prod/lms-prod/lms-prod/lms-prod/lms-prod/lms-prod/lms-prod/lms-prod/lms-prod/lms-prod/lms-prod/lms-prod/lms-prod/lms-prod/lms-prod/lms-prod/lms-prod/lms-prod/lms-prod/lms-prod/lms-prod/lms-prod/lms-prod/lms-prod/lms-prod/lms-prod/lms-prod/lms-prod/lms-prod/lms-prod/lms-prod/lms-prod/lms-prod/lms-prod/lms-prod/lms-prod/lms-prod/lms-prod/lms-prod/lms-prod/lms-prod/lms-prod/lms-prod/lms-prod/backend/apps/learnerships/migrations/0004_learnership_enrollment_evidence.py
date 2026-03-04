# Generated migration for learnership enrollment and prerequisite evidence

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('learnerships', '0003_alter_learnershipprogramme_title'),
    ]

    operations = [
        migrations.CreateModel(
            name='LearnershipEnrollment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('status', models.CharField(choices=[
                    ('provisional', 'Provisional - Pending Evidence'),
                    ('under_review', 'Under Review - Evidence Submitted'),
                    ('confirmed', 'Confirmed - Evidence Approved'),
                    ('rejected', 'Rejected - Evidence Not Sufficient'),
                    ('withdrawn', 'Withdrawn by Student'),
                    ('cancelled', 'Cancelled by Admin')
                ], default='provisional', help_text='Current enrollment status', max_length=20)),
                ('enrollment_date', models.DateTimeField(default=django.utils.timezone.now, help_text='When the student initially enrolled')),
                ('confirmed_date', models.DateTimeField(blank=True, help_text='When the enrollment was confirmed (evidence approved)', null=True)),
                ('rejection_reason', models.TextField(blank=True, help_text="Reason for rejection if status is 'rejected'")),
                ('admin_notes', models.TextField(blank=True, help_text='Internal notes from admin reviewing evidence')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('programme', models.ForeignKey(help_text='The learnership programme', on_delete=django.db.models.deletion.CASCADE, related_name='enrollments', to='learnerships.learnershipprogramme')),
                ('selected_city', models.ForeignKey(blank=True, help_text='City where student will take the learnership', null=True, on_delete=django.db.models.deletion.SET_NULL, to='learnerships.africancity')),
                ('selected_country', models.ForeignKey(blank=True, help_text='Country where student will take the learnership', null=True, on_delete=django.db.models.deletion.SET_NULL, to='learnerships.africancountry')),
                ('user', models.ForeignKey(help_text='Student enrolled in the learnership', on_delete=django.db.models.deletion.CASCADE, related_name='learnership_enrollments', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Learnership Enrollment',
                'verbose_name_plural': 'Learnership Enrollments',
                'ordering': ['-enrollment_date'],
            },
        ),
        migrations.CreateModel(
            name='PrerequisiteEvidence',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('prerequisite_key', models.CharField(help_text="Key of the prerequisite (e.g., 'high_school_math')", max_length=100)),
                ('prerequisite_name', models.CharField(help_text='Display name of the prerequisite', max_length=255)),
                ('evidence_file', models.FileField(help_text='Upload certificate, transcript, or proof document (PDF, JPG, PNG)', upload_to='learnership_evidence/%Y/%m/')),
                ('evidence_description', models.TextField(blank=True, help_text="Student's description of the evidence provided")),
                ('status', models.CharField(choices=[
                    ('pending', 'Pending Review'),
                    ('approved', 'Approved'),
                    ('rejected', 'Rejected - Resubmission Required')
                ], default='pending', help_text='Review status of this evidence', max_length=20)),
                ('reviewed_at', models.DateTimeField(blank=True, help_text='When the evidence was reviewed', null=True)),
                ('reviewer_notes', models.TextField(blank=True, help_text="Admin's notes on the evidence (reasons for approval/rejection)")),
                ('submitted_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('enrollment', models.ForeignKey(help_text='Associated enrollment', on_delete=django.db.models.deletion.CASCADE, related_name='prerequisite_evidences', to='learnerships.learnershipenrollment')),
                ('reviewed_by', models.ForeignKey(blank=True, help_text='Admin who reviewed this evidence', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='reviewed_evidences', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Prerequisite Evidence',
                'verbose_name_plural': 'Prerequisite Evidence',
                'ordering': ['-submitted_at'],
            },
        ),
        migrations.CreateModel(
            name='EnrollmentStatusHistory',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('from_status', models.CharField(blank=True, help_text='Previous status (blank if initial enrollment)', max_length=20)),
                ('to_status', models.CharField(help_text='New status', max_length=20)),
                ('reason', models.TextField(blank=True, help_text='Reason for status change')),
                ('changed_at', models.DateTimeField(auto_now_add=True)),
                ('changed_by', models.ForeignKey(blank=True, help_text='User who made the change (admin or system)', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='enrollment_status_changes', to=settings.AUTH_USER_MODEL)),
                ('enrollment', models.ForeignKey(help_text='Associated enrollment', on_delete=django.db.models.deletion.CASCADE, related_name='status_history', to='learnerships.learnershipenrollment')),
            ],
            options={
                'verbose_name': 'Enrollment Status History',
                'verbose_name_plural': 'Enrollment Status Histories',
                'ordering': ['-changed_at'],
            },
        ),
        migrations.AddConstraint(
            model_name='learnershipenrollment',
            constraint=models.UniqueConstraint(fields=('user', 'programme'), name='unique_user_programme'),
        ),
        migrations.AddConstraint(
            model_name='prerequisiteevidence',
            constraint=models.UniqueConstraint(fields=('enrollment', 'prerequisite_key'), name='unique_enrollment_prerequisite'),
        ),
    ]
