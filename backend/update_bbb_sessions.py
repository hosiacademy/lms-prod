from django.utils import timezone
from datetime import timedelta
from apps.bbb_integration.models import LiveSession

past_sessions = LiveSession.objects.filter(scheduled_start__lte=timezone.now())
count = past_sessions.count()

for session in past_sessions:
    duration = session.duration_minutes if session.duration_minutes > 0 else 60
    # Set to 1 day from now, or just some time in the future
    session.scheduled_start = timezone.now() + timedelta(days=1)
    session.scheduled_end = session.scheduled_start + timedelta(minutes=duration)
    session.status = 'scheduled'
    session.actual_start = None
    session.actual_end = None
    session.save()

print(f"Successfully updated {count} past sessions to be upcoming.")
