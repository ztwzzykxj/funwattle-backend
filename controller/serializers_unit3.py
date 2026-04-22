from rest_framework import serializers
from .models_unit3 import Unit3Session, Unit3ExerciseResult, WordProduction, WordChainAttempt, Unit3Progress

class Unit3ExerciseResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit3ExerciseResult
        fields = '__all__'

class Unit3SessionSerializer(serializers.ModelSerializer):
    exercise_results = Unit3ExerciseResultSerializer(many=True, read_only=True)
    
    class Meta:
        model = Unit3Session
        fields = '__all__'

class WordProductionSerializer(serializers.ModelSerializer):
    class Meta:
        model = WordProduction
        fields = '__all__'

class WordChainAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = WordChainAttempt
        fields = '__all__'

class Unit3ProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit3Progress
        fields = '__all__'
