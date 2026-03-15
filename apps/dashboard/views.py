from django.shortcuts import render
from apps.complaints.models import Complaint
from django.db.models import Count

def dashboard(request):
    if not request.user.is_authenticated:
        return render(request, 'landing.html')

    crime_stats=Complaint.objects.values('crime_type').annotate(total=Count('id'))
    total=Complaint.objects.count()
    pending=Complaint.objects.filter(status='pending').count()
    resolved=Complaint.objects.filter(status='resolved').count()

    return render(request,'dashboard.html',{
        'crime_stats':crime_stats,
        'total':total,
        'pending':pending,
        'resolved':resolved
    })