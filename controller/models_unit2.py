from django.db import models
import uuid

class Unit2Session(models.Model):
    """Tracks a child's progress through Unit 2 sessions (Syllables)"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='unit2_sessions')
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
        return f"Unit2 Session {self.session_number} - {self.child_profile.name}"


class Unit2ExerciseResult(models.Model):
    """Granular tracking of each exercise within Unit 2 sessions"""
    session = models.ForeignKey(Unit2Session, on_delete=models.CASCADE, related_name='exercise_results')
    exercise_type = models.CharField(max_length=50)  # 'hear', 'say', 'rhythm', 'chain'
    syllable = models.CharField(max_length=10, default='')  # 'sa', 'see', 'so', 'su', 'si'
    score = models.IntegerField(default=0)
    total_trials = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Unit2 {self.exercise_type} - {self.score}/{self.total_trials}"


class SyllableProduction(models.Model):
    """Stores syllable recordings and AI assessment results"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='syllable_productions')
    exercise = models.ForeignKey(Unit2ExerciseResult, on_delete=models.CASCADE, related_name='productions')
    syllable = models.CharField(max_length=10)  # 'sa', 'see', 'so', 'su', 'si'
    audio_url = models.URLField(null=True, blank=True)
    duration_ms = models.IntegerField(default=0)
    ai_assessment = models.JSONField(null=True, blank=True)  # {
        # 'is_correct': bool,
        # 'confidence': float,
        # 'feedback': str,
        # 'phoneme_accuracy': dict
    # }
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"SyllableProduction: {self.syllable} by {self.child_profile.name}"


class RhythmAttempt(models.Model):
    """Stores rhythm game attempts"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='rhythm_attempts')
    exercise = models.ForeignKey(Unit2ExerciseResult, on_delete=models.CASCADE, related_name='rhythm_attempts')
    pattern = models.CharField(max_length=50)  # 'sa-sa', 'see-see', etc.
    beats_matched = models.IntegerField(default=0)  # How many beats were on rhythm
    accuracy = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Rhythm: {self.pattern} - {self.accuracy*100}%"


class Unit2Progress(models.Model):
    """Overall Unit 2 mastery tracking"""
    child_profile = models.OneToOneField('Profile', on_delete=models.CASCADE, related_name='unit2_progress')
    current_session = models.IntegerField(default=1)
    syllables_mastered = models.JSONField(default=list)  # ['sa', 'see', 'so', 'su', 'si']
    sessions_completed = models.JSONField(default=list)  # [1, 2, 3] etc
    total_stars_earned = models.IntegerField(default=0)
    mastery_achieved = models.BooleanField(default=False)
    unlocked_units = models.JSONField(default=list)  # Units unlocked after mastery
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Unit2 Progress - {self.child_profile.name}"
