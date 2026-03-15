import os
import sys
from pathlib import Path
# ensure project root is on sys.path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','cybercrime_dashboard.settings')
import django
django.setup()
from apps.accounts.models import User

username='analyst'
email='analyst@example.com'
password='analyst123'

if User.objects.filter(username=username).exists():
    print('analyst user already exists')
else:
    user = User.objects.create_user(username=username, email=email, password=password)
    user.role = 'investigator'  # Set role to investigator (analyst)
    user.is_staff = True  # Allow access to admin interface
    user.save()
    print('analyst user created: username=analyst password=analyst123')