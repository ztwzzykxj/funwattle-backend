from django.db import models
import uuid

# ============== User Management Models ==============

class User(models.Model):
    """Mirrors Supabase Auth users, extends with app-specific data"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField()
    user_type = models.CharField(max_length=20, choices=[
        ('parent', 'Parent'),
        ('therapist', 'Therapist'),
    ])
    subscription_type = models.CharField(max_length=20, default='free_trial', choices=[
        ('free_trial', 'Free Trial'),
        ('paid', 'Paid'),
    ])
    subscription_start = models.DateTimeField(null=True, blank=True)
    subscription_end = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.email} ({self.user_type})"


class Profile(models.Model):
    """Represents all user personas (parent, therapist, child)"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    profile_type = models.CharField(max_length=20, choices=[
        ('parent', 'Parent'),
        ('therapist', 'Therapist'),
        ('child', 'Child'),
    ])
    name = models.CharField(max_length=100)
    profile_picture = models.URLField(null=True, blank=True)
    pin_hash = models.CharField(max_length=255, null=True, blank=True)
    child_details = models.JSONField(null=True, blank=True)
    coins = models.IntegerField(default=0)
    streak = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.profile_type})"


class User_Profile(models.Model):
    """Many-to-many relationship between Users and Profiles"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_profiles')
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='user_profiles')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'profile')

    def __str__(self):
        return f"{self.user.email} -> {self.profile.name}"


# ============== Learning Content Models ==============

class Learning_Unit(models.Model):
    """Top-level learning modules"""
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.URLField(null=True, blank=True)
    category = models.CharField(max_length=50, choices=[
        ('articulation', 'Articulation'),
        ('language_building', 'Language Building'),
        ('comprehension', 'Comprehension'),
    ])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Exercise(models.Model):
    """Individual activities within a Learning Unit"""
    learning_unit = models.ForeignKey(Learning_Unit, on_delete=models.CASCADE, related_name='exercises')
    title = models.CharField(max_length=200)
    description = models.TextField()
    exercise_type = models.CharField(max_length=20, choices=[
        ('multiple_drag', 'Multiple Drag'),
        ('multiple_select', 'Multiple Select'),
        ('ordered_drag', 'Ordered Drag'),
        ('speaking', 'Speaking'),
    ])
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} ({self.exercise_type})"


class Question(models.Model):
    """Individual questions/prompts within exercises"""
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name='questions')
    question_type = models.CharField(max_length=20)
    question_data = models.JSONField()  # Flexible content: text, options, correct answers
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Q{self.order}: {self.question_data.get('prompt', '')[:50]}"


# ============== Assignment & Progress Models ==============

class Assignment(models.Model):
    """Links Learning Units to Children with metadata"""
    learning_unit = models.ForeignKey(Learning_Unit, on_delete=models.CASCADE, related_name='assignments')
    assigned_to = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='assignments')
    assigned_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assignments')
    participation_type = models.CharField(max_length=20, choices=[
        ('required', 'Required'),
        ('recommended', 'Recommended'),
    ])
    num_question_attempts = models.IntegerField(default=3)
    due_date = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.learning_unit.title} -> {self.assigned_to.name}"


class Exercise_Result(models.Model):
    """Tracks child performance on exercises"""
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='exercise_results')
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    time_spent = models.IntegerField(default=0)  # seconds
    num_correct = models.IntegerField(default=0)
    num_incorrect = models.IntegerField(default=0)
    accuracy = models.FloatField(default=0.0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.exercise.title} - {self.accuracy}%"


class Question_Result(models.Model):
    """Granular tracking of individual question attempts"""
    exercise_result = models.ForeignKey(Exercise_Result, on_delete=models.CASCADE, related_name='question_results')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    time_spent = models.IntegerField(default=0)
    num_correct = models.IntegerField(default=0)
    num_incorrect = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Q{self.question.order} result"


# ============== AI/ML Models ==============

class Question_Embedding(models.Model):
    """Pre-computed embeddings of expected answers"""
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='embeddings')
    expected_answer_text = models.TextField()
    embedding = models.JSONField()  # Store as JSON array
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Embedding for Q{self.question.order}"


class Child_Embedding(models.Model):
    """Historical embeddings of child responses"""
    child_profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='embeddings')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    child_input_text = models.TextField()
    embedding = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.child_profile.name}'s answer to Q{self.question.order}"


class Rag_Context(models.Model):
    """Knowledge base for RAG (Retrieval-Augmented Generation)"""
    source_name = models.CharField(max_length=200)
    source_url = models.URLField(null=True, blank=True)
    content_chunk = models.TextField()
    embedding = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.source_name


# ============== Gamification Models ==============

class Mascot_Item(models.Model):
    """Store for purchasable mascot customization items"""
    item_type = models.CharField(max_length=20, choices=[
        ('head', 'Head'),
        ('torso', 'Torso'),
    ])
    name = models.CharField(max_length=100)
    icon_image = models.URLField(null=True, blank=True)
    mascot_image = models.JSONField()
    price = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.price} coins)"


class Inventory(models.Model):
    """Track items owned by child profiles"""
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='inventory')
    mascot_item = models.ForeignKey(Mascot_Item, on_delete=models.CASCADE)
    equipped = models.BooleanField(default=False)
    purchased_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('profile', 'mascot_item')

    def __str__(self):
        return f"{self.profile.name} - {self.mascot_item.name}"


# ============== Communication Models ==============

class Notification(models.Model):
    """Notifications sent to users (parents, therapists, children)"""
    NOTIFICATION_TYPES = [
        ('task_assigned', 'Task Assigned'),
        ('task_completed', 'Task Completed'),
        ('task_reminder', 'Task Reminder'),
        ('chat_message', 'New Message'),
        ('coins_earned', 'Coins Earned'),
    ]
    recipient = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.notification_type}: {self.title} -> {self.recipient.name}"


class Chat_Room(models.Model):
    """Conversation channels between parent/therapist about a child"""
    messenger_1 = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='chat_rooms_1')
    messenger_2 = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='chat_rooms_2')
    child = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='chat_rooms_about')
    room_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.room_name


class Chat_Message(models.Model):
    """Individual messages in chat rooms"""
    chat_room = models.ForeignKey(Chat_Room, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='messages')
    message_content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.name}: {self.message_content[:30]}"
