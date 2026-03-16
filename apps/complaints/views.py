from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from .forms import ComplaintForm, InvestigatorForm, ForensicReportForm
from .utils import calculate_hash, get_file_info, get_evidence_type_from_mime, verify_file_integrity
from .models import Complaint, StatusChange, ForensicReport, Notification
import os

def submit_complaint(request):

    form=ComplaintForm(request.POST or None,request.FILES or None, user=request.user)

    if form.is_valid():
        complaint=form.save(commit=False)
        complaint.reporter=request.user

        if request.FILES.get('evidence'):
            evidence_file = request.FILES['evidence']

            # Calculate hashes
            md5,sha256=calculate_hash(evidence_file)
            complaint.md5_hash=md5
            complaint.sha256_hash=sha256

            # Get file information
            size, mime_type = get_file_info(evidence_file)
            complaint.evidence_size = size
            complaint.evidence_mime_type = mime_type

            # Auto-detect evidence type if not specified
            if not complaint.evidence_type:
                complaint.evidence_type = get_evidence_type_from_mime(mime_type)

        complaint.save()
        StatusChange.objects.create(
            complaint=complaint,
            status=complaint.status,
            changed_by=None,  # No investigator yet
            notes="Complaint received"
        )
        
        # Send notification to all admins about new complaint
        from apps.accounts.models import User
        admins = User.objects.filter(is_superuser=True)
        for admin in admins:
            Notification.objects.create(
                complaint=complaint,
                from_user=request.user,
                to_user=admin,
                notification_type='new_complaint',
                subject=f'New Complaint: {complaint.crime_type} - {complaint.case_id}',
                message=f'A new cyber crime complaint has been filed by {request.user.username}. Case ID: {complaint.case_id}\n\nTitle: {complaint.title}'
            )
            
            # Send separate notification if evidence was uploaded
            if complaint.evidence:
                Notification.objects.create(
                    complaint=complaint,
                    from_user=request.user,
                    to_user=admin,
                    notification_type='evidence_uploaded',
                    subject=f'Evidence uploaded for case {complaint.case_id}',
                    message=f'Evidence file uploaded with the complaint: {complaint.evidence.name}\nFile size: {complaint.evidence_size} bytes\nMIME type: {complaint.evidence_mime_type}'
                )
        
        return redirect('dashboard')

    return render(request,'complaints/submit.html',{'form':form})


@login_required
def my_complaints(request):
    complaints=Complaint.objects.filter(reporter=request.user).order_by('-created_at')
    return render(request,'complaints/my_complaints.html',{'complaints':complaints})


@login_required
def complaint_track(request, case_id):
    complaint = Complaint.objects.filter(case_id=case_id, reporter=request.user).first()
    if not complaint:
        return redirect('my_complaints')
    status_changes = complaint.status_changes.all()
    return render(request, 'complaints/track.html', {'complaint': complaint, 'status_changes': status_changes})


def _is_investigator(user):
    return user.is_superuser or getattr(user,'role',None)=='investigator'


@login_required
def review_list(request):
    if not _is_investigator(request.user):
        return redirect('dashboard')

    complaints = Complaint.objects.all()

    # Apply filters
    filter_type = request.GET.get('filter')
    if filter_type == 'my_cases':
        complaints = complaints.filter(investigator=request.user)
    elif filter_type == 'unassigned':
        complaints = complaints.filter(investigator__isnull=True)

    complaints = complaints.order_by('-created_at')

    # Calculate statistics
    all_complaints = Complaint.objects.all()
    stats = {
        'total_complaints': all_complaints.count(),
        'pending_complaints': all_complaints.filter(status='pending').count(),
        'investigating_complaints': all_complaints.filter(status='investigating').count(),
        'resolved_complaints': all_complaints.filter(status='resolved').count(),
        'unassigned_complaints': all_complaints.filter(investigator__isnull=True).count(),
    }

    return render(request,'complaints/review_list.html',{
        'complaints': complaints,
        'stats': stats,
        'filter_type': filter_type
    })


@login_required
def complaint_detail(request, case_id):
    if not _is_investigator(request.user):
        return redirect('dashboard')
    complaint=Complaint.objects.filter(case_id=case_id).first()
    if not complaint:
        return redirect('dashboard')

    # Handle quick assign to me
    if request.POST.get('assign_to_me'):
        complaint.investigator = request.user
        complaint.save()
        StatusChange.objects.create(
            complaint=complaint,
            status=complaint.status,
            changed_by=request.user,
            notes=f"Case assigned to {request.user}"
        )
        
        # Send notification to reporter about case assignment
        Notification.objects.create(
            complaint=complaint,
            from_user=request.user,
            to_user=complaint.reporter,
            notification_type='case_assigned',
            subject=f'Your case {complaint.case_id} has been assigned',
            message=f'Your cyber crime complaint has been assigned to investigator {request.user.first_name or request.user.username}. Investigation is now in progress.'
        )
        
        return redirect('complaint_detail', case_id=case_id)

    form=InvestigatorForm(request.POST or None, instance=complaint)
    if form.is_valid():
        old_status = complaint.status
        old_investigator = complaint.investigator
        c = form.save()
        
        # Handle status change
        if c.status != old_status:
            StatusChange.objects.create(
                complaint=c,
                status=c.status,
                changed_by=request.user,
                notes=f"Status changed from {old_status} to {c.status}"
            )
            
            # Send appropriate notification based on status change
            if c.status == 'investigating':
                Notification.objects.create(
                    complaint=c,
                    from_user=request.user,
                    to_user=c.reporter,
                    notification_type='investigation_update',
                    subject=f'Investigation started on case {c.case_id}',
                    message=f'Your complaint is now under active investigation by our team.'
                )
            elif c.status == 'resolved':
                Notification.objects.create(
                    complaint=c,
                    from_user=request.user,
                    to_user=c.reporter,
                    notification_type='complaint_resolved',
                    subject=f'Your complaint {c.case_id} has been resolved',
                    message=f'Your cyber crime complaint has been resolved. Investigation complete. You can view details in your dashboard.'
                )
        
        # Handle investigator assignment change
        if c.investigator != old_investigator and c.investigator:
            Notification.objects.create(
                complaint=c,
                from_user=request.user,
                to_user=c.reporter,
                notification_type='case_assigned',
                subject=f'Case {c.case_id} reassigned to investigator {c.investigator.first_name or c.investigator.username}',
                message=f'Your case has been assigned to a new investigator for further investigation.'
            )
            
            # Notify new investigator
            Notification.objects.create(
                complaint=c,
                from_user=request.user,
                to_user=c.investigator,
                notification_type='case_assigned',
                subject=f'New case assigned: {c.case_id}',
                message=f'Case {c.case_id} ({c.crime_type}) has been assigned to you. Reporter: {c.reporter.username}'
            )
        
        return redirect('review_list')

    return render(request,'complaints/detail.html',{'complaint':complaint,'form':form})


@login_required
def verify_evidence_integrity(request, case_id):
    """Verify the integrity of evidence files using stored hash values"""
    if not _is_investigator(request.user):
        return redirect('dashboard')

    complaint = Complaint.objects.filter(case_id=case_id).first()
    if not complaint or not complaint.evidence:
        messages.error(request, "No evidence file found for this case.")
        return redirect('complaint_detail', case_id=case_id)

    # Get the full path to the evidence file
    evidence_path = os.path.join(settings.MEDIA_ROOT, complaint.evidence.name)

    # Verify file integrity
    verified, results = verify_file_integrity(
        evidence_path,
        expected_md5=complaint.md5_hash,
        expected_sha256=complaint.sha256_hash
    )

    if verified:
        complaint.hash_verified = True
        complaint.save()
        messages.success(request, "Evidence integrity verified successfully!")
    else:
        complaint.hash_verified = False
        complaint.save()
        messages.error(request, "Evidence integrity verification failed!")

    return render(request, 'complaints/verify_integrity.html', {
        'complaint': complaint,
        'verification_results': results,
        'overall_verified': verified
    })


@login_required
def upload_forensic_report(request, case_id):
    if not _is_investigator(request.user):
        return redirect('dashboard')
    complaint = Complaint.objects.filter(case_id=case_id).first()
    if not complaint:
        return redirect('review_list')

    if request.method == 'POST':
        form = ForensicReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.complaint = complaint
            report.uploaded_by = request.user
            report.save()
            
            # Send notification to reporter about forensic report upload
            Notification.objects.create(
                complaint=complaint,
                from_user=request.user,
                to_user=complaint.reporter,
                notification_type='evidence_uploaded',
                subject=f'Forensic report uploaded for case {complaint.case_id}',
                message=f'A forensic analysis report has been uploaded to your case. The investigation team has completed analysis of the evidence.'
            )
            
            # Send notification to admins
            from apps.accounts.models import User
            admins = User.objects.filter(is_superuser=True).exclude(id=request.user.id)
            for admin in admins:
                Notification.objects.create(
                    complaint=complaint,
                    from_user=request.user,
                    to_user=admin,
                    notification_type='investigation_update',
                    subject=f'Forensic report added to case {complaint.case_id}',
                    message=f'Investigator {request.user.username} has uploaded a forensic report for case {complaint.case_id}.'
                )
            
            return redirect('complaint_detail', case_id=case_id)
    else:
        form = ForensicReportForm()

    return render(request, 'complaints/upload_report.html', {
        'form': form,
        'complaint': complaint
    })