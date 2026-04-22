from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import Learning_Unit, Exercise, Question
from ..serializers import Learning_UnitSerializer, ExerciseSerializer, QuestionSerializer


@api_view(['GET'])
def list_learning_units(request):
    """List all learning units"""
    category = request.query_params.get('category')
    
    if category:
        units = Learning_Unit.objects.filter(category=category)
    else:
        units = Learning_Unit.objects.all()
    
    serializer = Learning_UnitSerializer(units, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_learning_unit(request, unit_id):
    """Get single learning unit"""
    try:
        unit = Learning_Unit.objects.get(id=unit_id)
        serializer = Learning_UnitSerializer(unit)
        return Response(serializer.data)
    except Learning_Unit.DoesNotExist:
        return Response({'error': 'Learning unit not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def list_exercises(request, unit_id):
    """Get exercises for learning unit"""
    try:
        unit = Learning_Unit.objects.get(id=unit_id)
        exercises = Exercise.objects.filter(learning_unit=unit).order_by('order')
        serializer = ExerciseSerializer(exercises, many=True)
        return Response(serializer.data)
    except Learning_Unit.DoesNotExist:
        return Response({'error': 'Learning unit not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_exercise(request, exercise_id):
    """Get single exercise"""
    try:
        exercise = Exercise.objects.get(id=exercise_id)
        serializer = ExerciseSerializer(exercise)
        return Response(serializer.data)
    except Exercise.DoesNotExist:
        return Response({'error': 'Exercise not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def list_questions(request, exercise_id):
    """Get questions for exercise"""
    try:
        exercise = Exercise.objects.get(id=exercise_id)
        questions = Question.objects.filter(exercise=exercise).order_by('order')
        serializer = QuestionSerializer(questions, many=True)
        return Response(serializer.data)
    except Exercise.DoesNotExist:
        return Response({'error': 'Exercise not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_question(request, question_id):
    """Get single question"""
    try:
        question = Question.objects.get(id=question_id)
        serializer = QuestionSerializer(question)
        return Response(serializer.data)
    except Question.DoesNotExist:
        return Response({'error': 'Question not found'}, status=status.HTTP_404_NOT_FOUND)
