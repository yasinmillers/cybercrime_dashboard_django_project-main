from django.db import models
from django.conf import settings
from .utils import generate_case_id

User=settings.AUTH_USER_MODEL

class Complaint(models.Model):

    CRIME_TYPES=(
        ('phishing','Phishing'),
        ('fraud','Online Fraud'),
        ('hacking','Account Hacking'),
        ('harassment','Cyber Harassment'),
        ('malware','Malware'),
    )

    STATUS=(
        ('pending','Pending'),
        ('investigating','Investigating'),
        ('resolved','Resolved'),
    )

    case_id=models.CharField(max_length=20,unique=True,default=generate_case_id)
    crime_type=models.CharField(max_length=50,choices=CRIME_TYPES)
    title=models.CharField(max_length=200)
    description=models.TextField()
    reporter_name=models.CharField(max_length=200,blank=True)
    reporter_contact=models.CharField(max_length=200,blank=True)
    city=models.CharField(max_length=100,blank=True)
    incident_datetime=models.DateTimeField(null=True,blank=True)
    evidence=models.FileField(upload_to='evidence/',blank=True)
    EVIDENCE_TYPES=(
        ('image','Image'),
        ('video','Video'),
        ('log','Log File'),
        ('disk_image','Disk Image'),
        ('network_capture','Network Capture'),
        ('screenshot','Screenshot'),
        ('email_headers','Email Headers'),
        ('transaction_logs','Transaction Logs'),
        ('chat','Chat Conversation'),
        ('document','Document'),
        ('other','Other'),
    )
    evidence_type=models.CharField(max_length=50,choices=EVIDENCE_TYPES,blank=True)
    evidence_size=models.PositiveIntegerField(blank=True,null=True)  # File size in bytes
    evidence_mime_type=models.CharField(max_length=100,blank=True)  # MIME type
    md5_hash=models.CharField(max_length=64,blank=True)
    sha256_hash=models.CharField(max_length=128,blank=True)
    hash_verified=models.BooleanField(default=False)  # Whether hash has been verified

    reporter=models.ForeignKey(User,on_delete=models.CASCADE)
    investigator=models.ForeignKey(User,null=True,blank=True,related_name='cases',on_delete=models.SET_NULL)

    status=models.CharField(max_length=20,choices=STATUS,default='pending')
    PRIORITY=(
        ('low','Low'),
        ('medium','Medium'),
        ('high','High'),
        ('critical','Critical'),
    )
    priority=models.CharField(max_length=20,choices=PRIORITY,default='medium')
    investigation_notes=models.TextField(blank=True)
    created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.case_id


class StatusChange(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name='status_changes')
    status = models.CharField(max_length=20, choices=Complaint.STATUS)
    changed_at = models.DateTimeField(auto_now_add=True)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.complaint.case_id} - {self.status} at {self.changed_at}"

    class Meta:
        ordering = ['changed_at']


class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('message', 'Message'),
        ('status_update', 'Status Update'),
        ('complaint_resolved', 'Complaint Resolved'),
        ('new_complaint', 'New Complaint'),
        ('evidence_uploaded', 'Evidence Uploaded'),
        ('case_assigned', 'Case Assigned'),
        ('investigation_update', 'Investigation Update'),
        ('system', 'System'),
    )
    
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name='notifications', null=True, blank=True)
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications')
    to_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, default='message')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.subject} - {self.to_user.username}"


class ForensicReport(models.Model):
    complaint = models.ForeignKey(Complaint, on_delete=models.CASCADE, related_name='forensic_reports')
    title = models.CharField(max_length=200)
    report_file = models.FileField(upload_to='forensic_reports/')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.complaint.case_id} - {self.title}"