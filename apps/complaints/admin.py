from django.contrib import admin
from .models import Complaint, StatusChange, ForensicReport, Notification

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('case_id', 'crime_type', 'status', 'priority', 'reporter', 'investigator', 'created_at')
    list_filter = ('crime_type', 'status', 'priority', 'created_at')
    search_fields = ('case_id', 'title', 'reporter__username', 'investigator__username')
    readonly_fields = ('case_id', 'created_at', 'md5_hash', 'sha256_hash')

@admin.register(StatusChange)
class StatusChangeAdmin(admin.ModelAdmin):
    list_display = ('complaint', 'status', 'changed_at', 'changed_by')
    list_filter = ('status', 'changed_at')
    search_fields = ('complaint__case_id',)
    readonly_fields = ('changed_at',)

@admin.register(ForensicReport)
class ForensicReportAdmin(admin.ModelAdmin):
    list_display = ('complaint', 'uploaded_by', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('complaint__case_id', 'uploaded_by__username')
    readonly_fields = ('uploaded_at',)

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('subject', 'from_user', 'to_user', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('subject', 'message', 'from_user__username', 'to_user__username')
    readonly_fields = ('created_at',)
