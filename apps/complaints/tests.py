from django.test import TestCase, Client
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from apps.accounts.models import User
from apps.complaints.models import Complaint, StatusChange


class ComplaintSubmissionTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='tester', email='tester@example.com', password='testpass')

    def test_anonymous_requires_contact(self):
        url = reverse('submit_complaint')
        data = {
            'reporter_name': 'Anon Victim',
            'crime_type': 'phishing',
            'title': 'Anon Test',
            'description': 'Anon desc'
        }
        resp = self.client.post(url, data)
        # form should not create a complaint since no contact provided
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Complaint.objects.filter(title='Anon Test').count(), 0)

    def test_authenticated_uses_user_email(self):
        self.client.login(username='tester', password='testpass')
        url = reverse('submit_complaint')
        data = {
            'reporter_name': 'Auth Victim',
            'crime_type': 'fraud',
            'title': 'Auth Test',
            'description': 'Auth desc'
        }
        resp = self.client.post(url, data, follow=True)
        self.assertEqual(resp.status_code, 200)
        # complaint created
        c = Complaint.objects.filter(title='Auth Test').first()
        self.assertIsNotNone(c)
        self.assertEqual(c.reporter, self.user)

    def test_file_upload_and_hashing(self):
        self.client.login(username='tester', password='testpass')
        url = reverse('submit_complaint')
        sample = SimpleUploadedFile('evidence.txt', b'test evidence data')
        data = {
            'reporter_name': 'File Victim',
            'crime_type': 'malware',
            'title': 'File Test',
            'description': 'File desc',
            'evidence': sample
        }
        resp = self.client.post(url, data, follow=True)
        self.assertEqual(resp.status_code, 200)
        c = Complaint.objects.filter(title='File Test').first()
        self.assertIsNotNone(c)
        self.assertTrue(len(c.md5_hash) > 0)
        self.assertTrue(len(c.sha256_hash) > 0)

    def test_status_change_on_submission(self):
        self.client.login(username='tester', password='testpass')
        url = reverse('submit_complaint')
        data = {
            'reporter_name': 'Status Victim',
            'crime_type': 'hacking',
            'title': 'Status Test',
            'description': 'Status desc'
        }
        resp = self.client.post(url, data, follow=True)
        self.assertEqual(resp.status_code, 200)
        c = Complaint.objects.filter(title='Status Test').first()
        self.assertIsNotNone(c)
        # Check that a StatusChange was created
        status_changes = StatusChange.objects.filter(complaint=c)
        self.assertEqual(status_changes.count(), 1)
        change = status_changes.first()
        self.assertEqual(change.status, 'pending')
        self.assertEqual(change.notes, 'Complaint received')
        self.assertIsNone(change.changed_by)
