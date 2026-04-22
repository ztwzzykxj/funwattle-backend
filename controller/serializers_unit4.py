from rest_framework import serializers
from .models_unit4 import Unit4Session, Unit4ExerciseResult, PhraseProduction, PhraseMatchAttempt, PhraseBuildAttempt, Unit4Progress

class Unit4ExerciseResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit4ExerciseResult
        fields = '__all__'

class Unit4SessionSerializer(serializers.ModelSerializer):
    exercise_results = Unit4ExerciseResultSerializer(many=True, read_only=True)
    
    class Meta:
        model = Unit4Session
        fields = '__all__'

class PhraseProductionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PhraseProduction
        fields = '__all__'

class PhraseMatchAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = PhraseMatchAttempt
        fields = '__all__'

class PhraseBuildAttemptSerializer(serializers.ModelSerializer):
    class Meta:
        model = PhraseBuildAttempt
        fields = '__all__'

class Unit4ProgressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit4Progress
        fields = '__all__'
