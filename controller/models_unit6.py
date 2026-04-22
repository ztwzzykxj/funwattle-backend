from django.db import models
import uuid

class Unit6Session(models.Model):
    """Tracks a child's progress through Unit 6 sessions (Conversation)"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='unit6_sessions')
    session_number = models.IntegerField()  # 1-5
    topic = models.CharField(max_length=100, default='')  # 'greetings', 'my_things', 'actions', 'feelings', 'storytime'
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
        return f"Unit6 Session {self.session_number} ({self.topic}) - {self.child_profile.name}"


class Unit6ExerciseResult(models.Model):
    """Granular tracking of each exercise within Unit 6 sessions"""
    session = models.ForeignKey(Unit6Session, on_delete=models.CASCADE, related_name='exercise_results')
    exercise_type = models.CharField(max_length=50)  # 'listen_respond', 'roleplay', 'story', 'qa'
    context = models.TextField(default='')  # The scenario or question context
    response = models.TextField(default='')  # Child's response
    score = models.IntegerField(default=0)
    total_trials = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Unit6 {self.exercise_type}: {self.response[:30]}"


class ConversationResponse(models.Model):
    """Stores conversation attempts and AI assessment"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='conversation_responses')
    exercise = models.ForeignKey(Unit6ExerciseResult, on_delete=models.CASCADE, related_name='responses')
    audio_url = models.URLField(null=True, blank=True)
    transcription = models.TextField(null=True, blank=True)
    duration_ms = models.IntegerField(default=0)
    ai_assessment = models.JSONField(null=True, blank=True)  # {
        # 'is_correct': bool,
        # 'sentence_completeness': float,
        # 'phoneme_accuracy': float,
        # 'fluency': float,
        # 'context_appropriateness': float,
        # 'feedback': str
    # }
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"ConversationResponse by {self.child_profile.name}: {self.transcription[:50] if self.transcription else 'No transcript'}"


class StoryCompletion(models.Model):
    """Stores story completion attempts"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='story_completions')
    exercise = models.ForeignKey(Unit6ExerciseResult, on_delete=models.CASCADE, related_name='story_attempts')
    story_prompt = models.TextField()
    selected_word = models.CharField(max_length=50)
    correct_word = models.CharField(max_length=50)
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Story: selected '{self.selected_word}' (correct: {self.is_correct})"


class QAAttempt(models.Model):
    """Stores Q&A game attempts"""
    child_profile = models.ForeignKey('Profile', on_delete=models.CASCADE, related_name='qa_attempts')
    exercise = models.ForeignKey(Unit6ExerciseResult, on_delete=models.CASCADE, related_name='qa_attempts')
    question = models.TextField()
    expected_answer = models.TextField()
    child_answer = models.TextField(null=True, blank=True)
    is_correct = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"QA: '{self.question[:30]}' -> {self.is_correct}"


class Unit6Progress(models.Model):
    """Overall Unit 6 mastery tracking"""
    child_profile = models.OneToOneField('Profile', on_delete=models.CASCADE, related_name='unit6_progress')
    current_session = models.IntegerField(default=1)
    topics_covered = models.JSONField(default=list)  # ['greetings', 'my_things', etc.]
    sessions_completed = models.JSONField(default=list)  # [1, 2, 3] etc
    total_stars_earned = models.IntegerField(default=0)
    mastery_achieved = models.BooleanField(default=False)
    unlocked_units = models.JSONField(default=list)  # Course complete, no more units
    program_complete = models.BooleanField(default=False)  # All 6 units mastered
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Unit6 Progress - {self.child_profile.name} (Mastery: {self.mastery_achieved})"
