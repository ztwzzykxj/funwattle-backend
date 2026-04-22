from rest_framework import serializers
from .models_unit2 import Unit2Session, Unit2ExerciseResult, SyllableProduction, RhythmAttempt, Unit2Progress

class Unit2ExerciseResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit2ExerciseResult
        fields = '__all__'

class Unit2SessionSerializer(serializers.ModelSerializer):
    exercise_results = Unit2ExerciseResultSerializer(many=True, read_only=True)
    
    class Meta:
        model = Unit2Session
        fields = '__all__'

class SyllableProductionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyllableProduction
        fields = '__all__'

class RhythmAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = RhythmAttempt
        fields = '__all__'

class Unit2ProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit2Progress
        fields = '__all__'
