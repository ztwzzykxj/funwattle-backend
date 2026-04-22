from django.db import models
import uuid

class Unit5Session(models.Model):
    """Tracks a child's progress through Unit 5 sessions (Sentences)"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='unit5_sessions')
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
        return f"Unit5 Session {self.session_number} - {self.child_profile.name}"


class Unit5ExerciseResult(models.Model):
    """Granular tracking of each exercise within Unit 5 sessions"""
    session = models.ForeignKey(Unit5Session, on_delete=models.CASCADE, related_name='exercise_results')
    exercise_type = models.CharField(max_length=50)  # 'listen', 'say', 'fill', 'build'
    sentence = models.CharField(max_length=200, default='')  # Full sentence
    score = models.IntegerField(default=0)
    total_trials = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Unit5 {self.exercise_type} - {self.sentence[:30]}"


class SentenceProduction(models.Model):
    """Stores sentence recordings and AI assessment results"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='sentence_productions')
    exercise = models.ForeignKey(Unit5ExerciseResult, on_delete=models.CASCADE, related_name='productions')
    sentence = models.CharField(max_length=200)
    audio_url = models.URLField(null=True, blank=True)
    duration_ms = models.IntegerField(default=0)
    ai_assessment = models.JSONField(null=True, blank=True)  # {
        # 'is_correct': bool,
        # 'confidence': float,
        # 'phoneme_accuracy': dict,
        # 'sentence_completeness': float,
        # 'feedback': str
    # }
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"SentenceProduction: {self.sentence[:30]} by {self.child_profile.name}"


class SentenceFillAttempt(models.Model):
    """Stores fill-in-the-blank attempts"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='sentence_fill_attempts')
    exercise = models.ForeignKey(Unit5ExerciseResult, on_delete=models.CASCADE, related_name='fill_attempts')
    target_sentence = models.CharField(max_length=200)
    filled_answer = models.CharField(max_length=200)
    blank_word = models.CharField(max_length=50)
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"SentenceFill: {self.filled_answer} ({'correct' if self.is_correct else 'wrong'})"


class SentenceBuildAttempt(models.Model):
    """Stores sentence building game attempts"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='sentence_build_attempts')
    exercise = models.ForeignKey(Unit5ExerciseResult, on_delete=models.CASCADE, related_name='build_attempts')
    target_sentence = models.CharField(max_length=200)
    built_sentence = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)
    words_used = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"SentenceBuild: {self.built_sentence[:30]} ({'correct' if self.is_correct else 'wrong'})"


class Unit5Progress(models.Model):
    """Overall Unit 5 mastery tracking"""
    child_profile = models.OneToOneField('Profile', on_delete=models.CASCADE, related_name='unit5_progress')
    current_session = models.IntegerField(default=1)
    sentences_mastered = models.JSONField(default=list)  # Sentences the child can say correctly
    sessions_completed = models.JSONField(default=list)  # [1, 2, 3] etc
    total_stars_earned = models.IntegerField(default=0)
    mastery_achieved = models.BooleanField(default=False)
    unlocked_units = models.JSONField(default=list)  # Units unlocked after mastery
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Unit5 Progress - {self.child_profile.name}"
