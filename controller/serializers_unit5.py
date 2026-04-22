from rest_framework import serializers
from .models_unit5 import Unit5Session, Unit5ExerciseResult, SentenceProduction, SentenceFillAttempt, SentenceBuildAttempt, Unit5Progress

class Unit5ExerciseResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit5ExerciseResult
        fields = '__all__'

class Unit5SessionSerializer(serializers.ModelSerializer):
    exercise_results = Unit5ExerciseResultSerializer(many=True, read_only=True)
    
    class Meta:
        model = Unit5Session
        fields = '__all__'

class SentenceProductionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SentenceProduction
        fields = '__all__'

class SentenceFillAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = SentenceFillAttempt
        fields = '__all__'

class SentenceBuildAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = SentenceBuildAttempt
        fields = '__all__'

class Unit5ProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit5Progress
        fields = '__all__'
