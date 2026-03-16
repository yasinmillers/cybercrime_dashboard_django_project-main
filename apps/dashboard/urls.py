from django.urls import path
from .views import (
    dashboard, get_notifications, mark_notification_as_read, send_message,
    reports, daily_report, investigation_report, evidence_log_report, case_statistics_report
)

urlpatterns=[
    path('', dashboard, name='dashboard'),
    path('api/notifications/', get_notifications, name='get_notifications'),
    path('api/notifications/<int:notification_id>/read/', mark_notification_as_read, name='mark_notification_as_read'),
    path('api/send-message/', send_message, name='send_message'),
    path('reports/', reports, name='reports'),
    path('reports/daily/<str:format>/', daily_report, name='daily_report'),
    path('reports/investigation/<str:format>/', investigation_report, name='investigation_report'),
    path('reports/evidence/<str:format>/', evidence_log_report, name='evidence_log_report'),
    path('reports/statistics/<str:format>/', case_statistics_report, name='case_statistics_report'),
]