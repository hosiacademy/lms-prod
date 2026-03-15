from django.utils import timezone
from datetime import timedelta
from apps.bbb_integration.models import LiveSession

# Update all sessions that are in the past OR have status not equal to 'scheduled'
past_sessions = LiveSession.objects.filter(scheduled_start__lte=timezone.now())
non_scheduled_sessions = LiveSession.objects.exclude(status='scheduled')

# Combine them uniquely
sessions_to_update = (past_sessions | non_scheduled_sessions).distinct()
count = sessions_to_update.count()

base_time = timezone.now()

for i, session in enumerate(sessions_to_update):
    duration = session.duration_minutes if session.duration_minutes > 0 else 60
    
    # Stagger them so they don't all start at the exact same minute
    session.scheduled_start = base_time + timedelta(days=1, hours=i)
    session.scheduled_end = session.scheduled_start + timedelta(minutes=duration)
    session.status = 'scheduled'
    session.actual_start = None
    session.actual_end = None
    session.save()

print(f"Successfully updated {count} sessions to be upcoming/scheduled.")
