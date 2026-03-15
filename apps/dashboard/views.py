from django.shortcuts import render
from apps.complaints.models import Complaint
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone
from datetime import timedelta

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