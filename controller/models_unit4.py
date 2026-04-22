from django.db import models
import uuid

class Unit4Session(models.Model):
    """Tracks a child's progress through Unit 4 sessions (Phrases)"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='unit4_sessions')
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
        return f"Unit4 Session {self.session_number} - {self.child_profile.name}"


class Unit4ExerciseResult(models.Model):
    """Granular tracking of each exercise within Unit 4 sessions"""
    session = models.ForeignKey(Unit4Session, on_delete=models.CASCADE, related_name='exercise_results')
    exercise_type = models.CharField(max_length=50)  # 'listen', 'say', 'match', 'build'
    phrase = models.CharField(max_length=100, default='')  # 'big sun', 'red sock', etc.
    score = models.IntegerField(default=0)
    total_trials = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Unit4 {self.exercise_type} - {self.phrase}: {self.score}/{self.total_trials}"


class PhraseProduction(models.Model):
    """Stores phrase recordings and AI assessment results"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='phrase_productions')
    exercise = models.ForeignKey(Unit4ExerciseResult, on_delete=models.CASCADE, related_name='productions')
    phrase = models.CharField(max_length=100)
    audio_url = models.URLField(null=True, blank=True)
    duration_ms = models.IntegerField(default=0)
    ai_assessment = models.JSONField(null=True, blank=True)  # {
        # 'is_correct': bool,
        # 'confidence': float,
        # 'phoneme_accuracy': dict,
        # 'phrase_completeness': float,
        # 'feedback': str
    # }
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"PhraseProduction: {self.phrase} by {self.child_profile.name}"


class PhraseMatchAttempt(models.Model):
    """Stores phrase matching game attempts"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='phrase_match_attempts')
    exercise = models.ForeignKey(Unit4ExerciseResult, on_delete=models.CASCADE, related_name='match_attempts')
    target_phrase = models.CharField(max_length=100)
    selected_phrase = models.CharField(max_length=100)
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"PhraseMatch: {self.target_phrase} -> {self.selected_phrase}"


class PhraseBuildAttempt(models.Model):
    """Stores phrase building game attempts"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='phrase_build_attempts')
    exercise = models.ForeignKey(Unit4ExerciseResult, on_delete=models.CASCADE, related_name='build_attempts')
    target_phrase = models.CharField(max_length=100)
    built_phrase = models.CharField(max_length=100)
    is_correct = models.BooleanField(default=False)
    words_used = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"PhraseBuild: {self.built_phrase} ({'correct' if self.is_correct else 'wrong'})"


class Unit4Progress(models.Model):
    """Overall Unit 4 mastery tracking"""
    child_profile = models.OneToOneField('Profile', on_delete=models.CASCADE, related_name='unit4_progress')
    current_session = models.IntegerField(default=1)
    phrases_mastered = models.JSONField(default=list)  # Phrases the child can say correctly
    sessions_completed = models.JSONField(default=list)  # [1, 2, 3] etc
    total_stars_earned = models.IntegerField(default=0)
    mastery_achieved = models.BooleanField(default=False)
    unlocked_units = models.JSONField(default=list)  # Units unlocked after mastery
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Unit4 Progress - {self.child_profile.name}"
