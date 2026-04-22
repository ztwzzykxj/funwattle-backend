/**
 * Progress Report Models
 * Parent and Therapist reports with clinical formatting
 */

from django.db import models
from django.contrib.auth.models import User
import uuid

class SessionResult(models.Model):
    """Individual session result"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    child_profile = models.ForeignKey('ChildProfile', on_delete=models.CASCADE, related_name='session_results')
    unit_id = models.IntegerField()
    session_id = models.IntegerField()
    total_attempts = models.IntegerField(default=0)
    correct_attempts = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)  # 0-100 percentage
    coins_earned = models.IntegerField(default=0)
    stars_earned = models.IntegerField(default=0)
    duration_minutes = models.IntegerField(default=0)
    prompt_level = models.IntegerField(default=1)  # 1=full prompt, 2=minimal, 3=independent
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']

class WordResult(models.Model):
    """Word-level breakdown"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_result = models.ForeignKey(SessionResult, on_delete=models.CASCADE, related_name='word_results')
    word = models.CharField(max_length=100)
    attempts = models.IntegerField(default=0)
    correct = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)

class ProgressReport(models.Model):
    """Generated progress reports"""
    REPORT_TYPE_CHOICES = [
        ('parent', 'Parent Report'),
        ('therapist', 'Therapist Report'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    child_profile = models.ForeignKey('ChildProfile', on_delete=models.CASCADE, related_name='progress_reports')
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES)
    unit_id = models.IntegerField()
    
    # Summary metrics
    total_sessions = models.IntegerField(default=0)
    average_accuracy = models.FloatField(default=0.0)
    accuracy_trend = models.CharField(max_length=20, default='improving')  # improving, declining, stable
    
    # Goal mastery
    goal_mastery = models.BooleanField(default=False)  # ≥80% across 2 consecutive sessions
    consecutive_sessions_met = models.IntegerField(default=0)
    
    # Prompt reduction (independence)
    prompt_reduction_percentage = models.FloatField(default=0.0)
    
    # Clinical insights
    strengths = models.JSONField(default=list)  # List of strength strings
    needs = models.JSONField(default=list)  # List of need strings
    
    # Recommendations
    recommendations = models.JSONField(default=list)  # List of recommendation strings
    next_session_focus = models.TextField(blank=True)
    
    # Report data (full JSON)
    report_data = models.JSONField(default=dict)
    
    created_at = models.DateTimeField(auto_now_add=True)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    
    class Meta:
        ordering = ['-created_at']
