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

username='admin'
email='admin@example.com'
password='adminpass'

if User.objects.filter(username=username).exists():
    print('superuser already exists')
else:
    User.objects.create_superuser(username,email,password)
    print('superuser created: username=admin password=adminpass')
