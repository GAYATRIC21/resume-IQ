from django.contrib import admin
from .models import ResumeAnalysis


@admin.register(ResumeAnalysis)
class ResumeAnalysisAdmin(admin.ModelAdmin):
    list_display = ['id', 'file_name', 'job_title', 'overall_score', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['file_name', 'job_title', 'summary']
    readonly_fields = ['created_at', 'updated_at', 'raw_text']
    ordering = ['-created_at']
