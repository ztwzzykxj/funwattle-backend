from django.db import models
import uuid

class Unit3Session(models.Model):
    """Tracks a child's progress through Unit 3 sessions (Words)"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='unit3_sessions')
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
        return f"Unit3 Session {self.session_number} - {self.child_profile.name}"


class Unit3ExerciseResult(models.Model):
    """Granular tracking of each exercise within Unit 3 sessions"""
    session = models.ForeignKey(Unit3Session, on_delete=models.CASCADE, related_name='exercise_results')
    exercise_type = models.CharField(max_length=50)  # 'listen', 'say', 'hunt', 'chain'
    word = models.CharField(max_length=50, default='')  # 'sun', 'sock', etc.
    score = models.IntegerField(default=0)
    total_trials = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Unit3 {self.exercise_type} - {self.word}: {self.score}/{self.total_trials}"


class WordProduction(models.Model):
    """Stores word recordings and AI assessment results"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='word_productions')
    exercise = models.ForeignKey(Unit3ExerciseResult, on_delete=models.CASCADE, related_name='productions')
    word = models.CharField(max_length=50)
    audio_url = models.URLField(null=True, blank=True)
    duration_ms = models.IntegerField(default=0)
    ai_assessment = models.JSONField(null=True, blank=True)  # {
        # 'is_correct': bool,
        # 'confidence': float,
        # 'phoneme_accuracy': dict,
        # 'feedback': str
    # }
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"WordProduction: {self.word} by {self.child_profile.name}"


class WordChainAttempt(models.Model):
    """Stores word chain attempts"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='word_chain_attempts')
    exercise = models.ForeignKey(Unit3ExerciseResult, on_delete=models.CASCADE, related_name='chain_attempts')
    chain_words = models.JSONField(default=list)  # ['sun', 'sand', 'sock']
    words_correct = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"WordChain: {' → '.join(self.chain_words)}"


class Unit3Progress(models.Model):
    """Overall Unit 3 mastery tracking"""
    child_profile = models.OneToOneField('Profile', on_delete=models.CASCADE, related_name='unit3_progress')
    current_session = models.IntegerField(default=1)
    words_mastered = models.JSONField(default=list)  # Words the child can say correctly
    sessions_completed = models.JSONField(default=list)  # [1, 2, 3] etc
    total_stars_earned = models.IntegerField(default=0)
    mastery_achieved = models.BooleanField(default=False)
    unlocked_units = models.JSONField(default=list)  # Units unlocked after mastery
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Unit3 Progress - {self.child_profile.name}"
