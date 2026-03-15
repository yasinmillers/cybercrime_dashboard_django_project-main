from django.shortcuts import render,redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm

def register(request):
    form=RegisterForm(request.POST or None)
    if form.is_valid():
        user=form.save()
        login(request,user)
        return redirect('dashboard')
    return render(request,'accounts/register.html',{'form':form})

@login_required
def profile(request):
    """User profile view"""
    user = request.user

    # Calculate statistics for investigators
    stats = {}
    if user.role == 'investigator':
        stats = {
            'cases_resolved': user.cases.filter(status='resolved').count(),
            'cases_investigating': user.cases.filter(status='investigating').count(),
            'cases_pending': user.cases.filter(status='pending').count(),
            'recent_cases': user.cases.all()[:5],  # Get last 5 cases
        }

    return render(request, 'accounts/profile.html', {
        'user': user,
        'stats': stats,
    })