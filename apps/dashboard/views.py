from django.shortcuts import render
from apps.complaints.models import Complaint, Notification
from apps.complaints.report_utils import (
    generate_daily_cybercrime_report,
    generate_investigation_progress_report,
    generate_evidence_log_report,
    generate_case_statistics_report,
    export_to_pdf,
    export_to_csv,
    export_to_excel
)
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.decorators import login_required

def dashboard(request):
    if not request.user.is_authenticated:
        return render(request, 'landing.html')

    crime_stats=Complaint.objects.values('crime_type').annotate(total=Count('id'))
    total=Complaint.objects.count()
    pending=Complaint.objects.filter(status='pending').count()
    resolved=Complaint.objects.filter(status='resolved').count()

    # Calculate daily breakdown for the last 30 days
    thirty_days_ago = timezone.now() - timedelta(days=30)
    daily_stats = (
        Complaint.objects
        .filter(created_at__gte=thirty_days_ago)
        .annotate(date=TruncDate('created_at'))
        .values('date')
        .annotate(total=Count('id'))
        .order_by('date')
    )

    return render(request,'dashboard.html',{
        'crime_stats':crime_stats,
        'daily_stats':daily_stats,
        'total':total,
        'pending':pending,
        'resolved':resolved
    })


@require_http_methods(["GET"])
@login_required
def get_notifications(request):
    """Get user notifications in JSON format"""
    notifications = Notification.objects.filter(to_user=request.user).order_by('-created_at')[:20]
    unread_count = Notification.objects.filter(to_user=request.user, is_read=False).count()
    
    notif_data = []
    for notif in notifications:
        notif_data.append({
            'id': notif.id,
            'subject': notif.subject,
            'message': notif.message,
            'type': notif.notification_type,
            'is_read': notif.is_read,
            'from_user': notif.from_user.username,
            'created_at': notif.created_at.strftime('%Y-%m-%d %H:%M'),
            'complaint_id': notif.complaint.case_id if notif.complaint else None,
        })
    
    return JsonResponse({
        'notifications': notif_data,
        'unread_count': unread_count
    })


@require_http_methods(["POST"])
@login_required
@csrf_protect
def mark_notification_as_read(request, notification_id):
    """Mark a notification as read"""
    try:
        notif = Notification.objects.get(id=notification_id, to_user=request.user)
        notif.is_read = True
        notif.save()
        return JsonResponse({'success': True})
    except Notification.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Notification not found'})


@require_http_methods(["POST"])
@login_required
@csrf_protect
def send_message(request):
    """Send a message to admin/analyst"""
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Not authenticated'})
    
    complaint_id = request.POST.get('complaint_id')
    message = request.POST.get('message')
    
    if not message or not complaint_id:
        return JsonResponse({'success': False, 'error': 'Missing required fields'})
    
    try:
        complaint = Complaint.objects.get(id=complaint_id, reporter=request.user)
        
        # Send message to investigator if assigned, otherwise to all admins
        if complaint.investigator:
            Notification.objects.create(
                complaint=complaint,
                from_user=request.user,
                to_user=complaint.investigator,
                notification_type='message',
                subject=f"New message on case {complaint.case_id}",
                message=message
            )
        else:
            # Create notification for all admins
            from apps.accounts.models import User
            admins = User.objects.filter(is_superuser=True)
            for admin in admins:
                Notification.objects.create(
                    complaint=complaint,
                    from_user=request.user,
                    to_user=admin,
                    notification_type='message',
                    subject=f"New message on case {complaint.case_id}",
                    message=message
                )
        
        return JsonResponse({'success': True})
    except Complaint.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Complaint not found'})


@login_required
def reports(request):
    """Reports overview page"""
    if not (request.user.is_superuser or getattr(request.user, 'role', None) == 'investigator'):
        return redirect('dashboard')
    
    # Get statistics for dashboard
    stats = {
        'total_complaints': Complaint.objects.count(),
        'pending': Complaint.objects.filter(status='pending').count(),
        'investigating': Complaint.objects.filter(status='investigating').count(),
        'resolved': Complaint.objects.filter(status='resolved').count(),
        'with_evidence': Complaint.objects.filter(evidence__isnull=False).count(),
    }
    
    return render(request, 'reports/index.html', {'stats': stats})


@login_required
def daily_report(request, format='html'):
    """Generate daily cybercrime report"""
    if not (request.user.is_superuser or getattr(request.user, 'role', None) == 'investigator'):
        return redirect('dashboard')
    
    days = int(request.GET.get('days', 7))
    data = generate_daily_cybercrime_report(days)
    
    if format == 'pdf':
        # Convert to format suitable for PDF
        pdf_data = {f'Day {i+1}': item['total'] for i, item in enumerate(data)}
        return export_to_pdf('Daily Cybercrime Report', pdf_data, f'daily_report_{days}days.pdf')
    
    elif format == 'csv':
        return export_to_csv('Daily Cybercrime Report', data, f'daily_report_{days}days.csv')
    
    elif format == 'excel':
        return export_to_excel('Daily Cybercrime Report', data, f'daily_report_{days}days.xlsx')
    
    return render(request, 'reports/daily_report.html', {'data': data, 'days': days})


@login_required
def investigation_report(request, format='html'):
    """Generate investigation progress report"""
    if not (request.user.is_superuser or getattr(request.user, 'role', None) == 'investigator'):
        return redirect('dashboard')
    
    data = generate_investigation_progress_report()
    
    if format == 'pdf':
        pdf_data = {
            'Total Complaints': data['total_complaints'],
            'Pending': data['pending'],
            'Investigating': data['investigating'],
            'Resolved': data['resolved'],
            'Avg Resolution Time (days)': data['average_resolution_time']
        }
        return export_to_pdf('Investigation Progress Report', pdf_data, 'investigation_report.pdf')
    
    elif format == 'csv':
        csv_data = [
            {'Metric': 'Total Complaints', 'Count': data['total_complaints']},
            {'Metric': 'Pending', 'Count': data['pending']},
            {'Metric': 'Investigating', 'Count': data['investigating']},
            {'Metric': 'Resolved', 'Count': data['resolved']},
        ]
        return export_to_csv('Investigation Progress Report', csv_data, 'investigation_report.csv')
    
    elif format == 'excel':
        excel_data = [
            {'Status': 'Total Complaints', 'Count': data['total_complaints']},
            {'Status': 'Pending', 'Count': data['pending']},
            {'Status': 'Investigating', 'Count': data['investigating']},
            {'Status': 'Resolved', 'Count': data['resolved']},
        ]
        return export_to_excel('Investigation Progress Report', excel_data, 'investigation_report.xlsx')
    
    return render(request, 'reports/investigation_report.html', {'data': data})


@login_required
def evidence_log_report(request, format='html'):
    """Generate evidence logs report"""
    if not (request.user.is_superuser or getattr(request.user, 'role', None) == 'investigator'):
        return redirect('dashboard')
    
    data = generate_evidence_log_report()
    
    if format == 'pdf':
        pdf_data = {
            'Total Evidence Files': data['total_evidence'],
            'Verified': data['verified_count'],
            'Unverified': data['unverified_count'],
        }
        return export_to_pdf('Evidence Logs Report', pdf_data, 'evidence_log_report.pdf')
    
    elif format == 'csv':
        csv_data = list(data['evidence_details'])
        return export_to_csv('Evidence Logs Report', csv_data, 'evidence_log_report.csv')
    
    elif format == 'excel':
        excel_data = [
            {'Case ID': item['case_id'], 'Type': item['evidence_type'], 
             'MIME Type': item['evidence_mime_type'], 'Size (bytes)': item['evidence_size'],
             'Verified': item['hash_verified']}
            for item in data['evidence_details']
        ]
        return export_to_excel('Evidence Logs Report', excel_data, 'evidence_log_report.xlsx')
    
    return render(request, 'reports/evidence_log_report.html', {'data': data})


@login_required
def case_statistics_report(request, format='html'):
    """Generate case statistics report"""
    if not (request.user.is_superuser or getattr(request.user, 'role', None) == 'investigator'):
        return redirect('dashboard')
    
    data = generate_case_statistics_report()
    
    if format == 'pdf':
        pdf_data = {
            'Total Cases': data['total'],
            'With Evidence': data['with_evidence'],
            'Without Evidence': data['without_evidence'],
            'Assigned': data['assigned_cases'],
            'Unassigned': data['unassigned_cases'],
        }
        return export_to_pdf('Case Statistics Report', pdf_data, 'case_statistics_report.pdf')
    
    elif format == 'csv':
        csv_data = [
            {'Category': 'Total Cases', 'Count': data['total']},
            {'Category': 'With Evidence', 'Count': data['with_evidence']},
            {'Category': 'Without Evidence', 'Count': data['without_evidence']},
            {'Category': 'Assigned Cases', 'Count': data['assigned_cases']},
            {'Category': 'Unassigned Cases', 'Count': data['unassigned_cases']},
        ]
        return export_to_csv('Case Statistics Report', csv_data, 'case_statistics_report.csv')
    
    elif format == 'excel':
        excel_data = [
            {'Category': 'Total Cases', 'Count': data['total']},
            {'Category': 'With Evidence', 'Count': data['with_evidence']},
            {'Category': 'Without Evidence', 'Count': data['without_evidence']},
            {'Category': 'Assigned Cases', 'Count': data['assigned_cases']},
            {'Category': 'Unassigned Cases', 'Count': data['unassigned_cases']},
        ]
        return export_to_excel('Case Statistics Report', excel_data, 'case_statistics_report.xlsx')
    
    return render(request, 'reports/case_statistics_report.html', {'data': data})