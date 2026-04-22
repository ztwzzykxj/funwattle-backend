from rest_framework import serializers
from .models_unit1 import Unit1Session, Unit1ExerciseResult, SoundProduction, Unit1Progress

class Unit1ExerciseResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit1ExerciseResult
        fields = '__all__'

class Unit1SessionSerializer(serializers.ModelSerializer):
    exercise_results = Unit1ExerciseResultSerializer(many=True, read_only=True)
    
    class Meta:
        model = Unit1Session
        fields = '__all__'

class SoundProductionSerializer(serializers.ModelSerializer):
    class Meta:
        model = SoundProduction
        fields = '__all__'

class Unit1ProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit1Progress
        fields = '__all__'
