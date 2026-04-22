from rest_framework import serializers
from .models_unit6 import (
    Unit6Session, 
    Unit6ExerciseResult, 
    ConversationResponse, 
    StoryCompletion, 
    QAAttempt, 
    Unit6Progress
)

class Unit6ExerciseResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit6ExerciseResult
        fields = '__all__'

class Unit6SessionSerializer(serializers.ModelSerializer):
    exercise_results = Unit6ExerciseResultSerializer(many=True, read_only=True)
    
    class Meta:
        model = Unit6Session
        fields = '__all__'

class ConversationResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConversationResponse
        fields = '__all__'

class StoryCompletionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StoryCompletion
        fields = '__all__'

class QAAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = QAAttempt
        fields = '__all__'

class Unit6ProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit6Progress
        fields = '__all__'
