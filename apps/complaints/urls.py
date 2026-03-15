from django.urls import path
from . import views

urlpatterns=[
path('submit/',views.submit_complaint,name='submit_complaint'),
path('my/',views.my_complaints,name='my_complaints'),
path('track/<str:case_id>/',views.complaint_track,name='complaint_track'),
path('review/',views.review_list,name='review_list'),
path('review/<str:case_id>/',views.complaint_detail,name='complaint_detail'),
path('review/<str:case_id>/upload-report/',views.upload_forensic_report,name='upload_forensic_report'),
path('review/<str:case_id>/verify-integrity/',views.verify_evidence_integrity,name='verify_evidence_integrity'),
]