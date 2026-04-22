from django.db import models
import uuid

class Unit1Session(models.Model):
    """Tracks a child's progress through Unit 1 sessions"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='unit1_sessions')
    session_number = models.IntegerField()  # 1-5
    completed = models.BooleanField(default=False)
    score = models.IntegerField(default=0)
    total_trials = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    time_spent_seconds = models.IntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('child_profile', 'session_number')
    
    def __str__(self):
        return f"Unit1 Session {self.session_number} - {self.child_profile.name}"


class Unit1ExerciseResult(models.Model):
    """Granular tracking of each exercise within Unit 1 sessions"""
    session = models.ForeignKey(Unit1Session, on_delete=models.CASCADE, related_name='exercise_results')
    exercise_type = models.CharField(max_length=50)  # 'hear', 'make', 'hold', 'copy', 'control'
    score = models.IntegerField(default=0)
    total_trials = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.exercise_type} - {self.score}/{self.total_trials}"


class SoundProduction(models.Model):
    """Stores audio recordings and AI assessment results"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='sound_productions')
    exercise = models.ForeignKey(Unit1ExerciseResult, on_delete=models.CASCADE, related_name='productions')
    audio_url = models.URLField(null=True, blank=True)  # Storage reference
    duration_ms = models.IntegerField(default=0)
    ai_assessment = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"SoundProduction by {self.child_profile.name} at {self.created_at}"


class Unit1Progress(models.Model):
    """Overall Unit 1 mastery tracking"""
    child_profile = models.OneToOneField('Profile', on_delete=models.CASCADE, related_name='unit1_progress')
    current_session = models.IntegerField(default=1)
    current_level = models.IntegerField(default=1)  # For hold sound: 2s, 3s, 4s
    sessions_completed = models.JSONField(default=list)  # [1, 2, 3] etc
    total_stars_earned = models.IntegerField(default=0)
    mastery_achieved = models.BooleanField(default=False)
    unlocked_units = models.JSONField(default=list)  # Units unlocked after mastery
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Unit1 Progress - {self.child_profile.name}"
