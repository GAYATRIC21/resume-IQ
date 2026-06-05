from django.db import models
from django.utils import timezone
import json


class ResumeAnalysis(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('analyzing', 'Analyzing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    # Upload info
    file = models.FileField(upload_to='resumes/', null=True, blank=True)
    file_name = models.CharField(max_length=255, blank=True)
    raw_text = models.TextField(blank=True)

    # Job context
    job_title = models.CharField(max_length=200, blank=True)
    job_description = models.TextField(blank=True)

    # Analysis results
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    overall_score = models.IntegerField(null=True, blank=True)
    summary = models.TextField(blank=True)

    # JSON fields for structured data
    skills_found = models.JSONField(default=list, blank=True)
    skills_missing = models.JSONField(default=list, blank=True)
    strengths = models.JSONField(default=list, blank=True)
    improvements = models.JSONField(default=list, blank=True)
    section_scores = models.JSONField(default=dict, blank=True)
    keywords = models.JSONField(default=list, blank=True)
    ats_tips = models.JSONField(default=list, blank=True)

    # Error handling
    error_message = models.TextField(blank=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Resume Analysis'
        verbose_name_plural = 'Resume Analyses'

    def __str__(self):
        return f"Analysis #{self.pk} - {self.file_name or 'No file'} ({self.status})"

    def get_score_label(self):
        if self.overall_score is None:
            return 'N/A'
        if self.overall_score >= 80:
            return 'Excellent'
        elif self.overall_score >= 60:
            return 'Good'
        elif self.overall_score >= 40:
            return 'Fair'
        else:
            return 'Needs Work'

    def get_score_color(self):
        if self.overall_score is None:
            return 'gray'
        if self.overall_score >= 80:
            return 'emerald'
        elif self.overall_score >= 60:
            return 'blue'
        elif self.overall_score >= 40:
            return 'amber'
        else:
            return 'red'
