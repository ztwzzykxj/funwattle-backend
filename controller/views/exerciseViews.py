"""
Exercise views for FunWattle API
Provides /exercises/assigned/, /speech/assess/, /user/progress/update/ endpoints
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.utils import timezone
from ..models import Profile, Assignment, Exercise, Question, Exercise_Result
from ..serializers import ProfileSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_assigned_exercises(request):
    """
    Get exercises assigned to a child profile
    GET /exercises/assigned/
    Headers: X-User-Id (user_id), X-Profile-Id (profile_id for child)
    """
    profile_id = request.headers.get('X-Profile-Id')
    
    if not profile_id:
        return Response(
            {'error': 'Profile ID required in X-Profile-Id header'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        profile = Profile.objects.get(id=profile_id, profile_type='child')
    except Profile.DoesNotExist:
        return Response(
            {'error': 'Child profile not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    assignments = Assignment.objects.filter(assigned_to=profile)
    
    result = []
    for assignment in assignments:
        unit = assignment.learning_unit
        exercises = Exercise.objects.filter(learning_unit=unit)
        
        exercise_data = []
        for ex in exercises:
            results = Exercise_Result.objects.filter(
                exercise=ex, 
                assignment__assigned_to=profile
            ).first()
            
            exercise_data.append({
                'exercise_id': str(ex.id),
                'title': ex.title,
                'exercise_type': ex.exercise_type,
                'completed': results.completed_at is not None,
                'accuracy': results.accuracy if results else None
            })
        
        result.append({
            'assignment_id': str(assignment.id),
            'learning_unit': {
                'unit_id': str(unit.id),
                'title': unit.title,
                'description': unit.description,
                'category': unit.category,
                'image': unit.image
            },
            'participation_type': assignment.participation_type,
            'due_date': assignment.due_date.isoformat() if assignment.due_date else None,
            'completed_at': assignment.completed_at.isoformat() if assignment.completed_at else None,
            'exercises': exercise_data
        })
    
    return Response({'assignments': result})


@api_view(['POST'])
@permission_classes([AllowAny])
def assess_speech(request):
    """
    Submit speech for AI assessment
    POST /speech/assess/
    Body: { profile_id, exercise_id, audio_data, expected_text }
    """
    profile_id = request.data.get('profile_id')
    exercise_id = request.data.get('exercise_id')
    audio_data = request.data.get('audio_data')
    expected_text = request.data.get('expected_text')
    
    if not profile_id or not exercise_id:
        return Response(
            {'error': 'Profile ID and Exercise ID are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # TODO: Integrate with Azure Speech Services
    
    return Response({
        'success': True,
        'transcription': expected_text or 'Sample transcription',
        'assessment': {
            'pronunciation_score': 85,
            'fluency_score': 80,
            'overall_score': 82,
            'feedback': 'Good job! Keep practicing the /s/ sound at the beginning of words.'
        },
        'coins_earned': 5
    })


@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_progress(request):
    """
    Update user progress and coins
    PUT /user/progress/update/
    Body: { profile_id, exercise_id, score, coins }
    """
    profile_id = request.data.get('profile_id')
    exercise_id = request.data.get('exercise_id')
    score = request.data.get('score', 0)
    coins = request.data.get('coins', 0)
    
    if not profile_id:
        return Response(
            {'error': 'Profile ID is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        profile = Profile.objects.get(id=profile_id)
    except Profile.DoesNotExist:
        return Response(
            {'error': 'Profile not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    profile.coins = max(0, profile.coins + coins)
    profile.save()
    
    if exercise_id:
        try:
            exercise = Exercise.objects.get(id=exercise_id)
            assignment = Assignment.objects.filter(
                assigned_to=profile,
                learning_unit=exercise.learning_unit
            ).first()
            
            if assignment:
                result, created = Exercise_Result.objects.get_or_create(
                    assignment=assignment,
                    exercise=exercise,
                    defaults={'accuracy': score}
                )
                if not created:
                    result.accuracy = (result.accuracy + score) / 2
                    result.completed_at = timezone.now()
                    result.save()
        except Exercise.DoesNotExist:
            pass
    
    return Response({
        'success': True,
        'profile_id': str(profile.id),
        'coins': profile.coins,
        'streak': profile.streak
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_learning_units(request):
    """
    List all learning units
    GET /content/learning_units/
    """
    from ..models import Learning_Unit
    
    units = Learning_Unit.objects.all()
    result = []
    for unit in units:
        result.append({
            'unit_id': str(unit.id),
            'title': unit.title,
            'description': unit.description,
            'category': unit.category,
            'image': unit.image,
            'num_exercises': unit.exercises.count()
        })
    
    return Response({'learning_units': result})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_learning_unit(request, unit_id):
    """
    Get learning unit details with exercises
    GET /content/<unit_id>/
    """
    from ..models import Learning_Unit
    
    try:
        unit = Learning_Unit.objects.get(id=unit_id)
    except Learning_Unit.DoesNotExist:
        return Response(
            {'error': 'Learning unit not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    exercises = Exercise.objects.filter(learning_unit=unit)
    exercise_list = []
    for ex in exercises:
        exercise_list.append({
            'exercise_id': str(ex.id),
            'title': ex.title,
            'description': ex.description,
            'exercise_type': ex.exercise_type,
            'order': ex.order
        })
    
    return Response({
        'unit_id': str(unit.id),
        'title': unit.title,
        'description': unit.description,
        'category': unit.category,
        'image': unit.image,
        'exercises': exercise_list
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_exercise(request, exercise_id):
    """
    Get exercise details with questions
    GET /content/exercise/<exercise_id>/
    """
    try:
        exercise = Exercise.objects.get(id=exercise_id)
    except Exercise.DoesNotExist:
        return Response(
            {'error': 'Exercise not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    questions = Question.objects.filter(exercise=exercise).order_by('order')
    question_list = []
    for q in questions:
        question_list.append({
            'question_id': str(q.id),
            'question_type': q.question_type,
            'question_data': q.question_data,
            'order': q.order
        })
    
    return Response({
        'exercise_id': str(exercise.id),
        'title': exercise.title,
        'description': exercise.description,
        'exercise_type': exercise.exercise_type,
        'questions': question_list
    })
