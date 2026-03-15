import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cybercrime_dashboard.settings')
import django
django.setup()
from apps.accounts.models import User
from apps.complaints.models import Complaint

# use admin user created earlier
user = User.objects.filter(username='admin').first()
if not user:
    print('admin user not found')
    sys.exit(1)

c = Complaint.objects.create(
    reporter=user,
    reporter_name='Test Victim',
    reporter_contact='victim@example.com',
    crime_type='phishing',
    title='Test phishing incident',
    description='Received a phishing email asking for credentials.',
)
print('Created complaint:')
print(' case_id:', c.case_id)
print(' reporter:', c.reporter_name, '<'+c.reporter_contact+'>')
print(' type:', c.crime_type)
print(' status:', c.status)
print(' created_at:', c.created_at)
