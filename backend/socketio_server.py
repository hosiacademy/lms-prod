import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lms_project.settings')
django.setup()

# Replace the line below with your actual socket.io / event handlers code
from django.contrib.auth.models import User
# ... rest of your socketio code here ...
