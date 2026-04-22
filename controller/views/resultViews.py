from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import Exercise_Result, Question_Result, Assignment, Profile, Exercise
from ..serializers import Exercise_ResultSerializer, Question_ResultSerializer
from django.utils import timezone


@api_view(['POST'])
def submit_exercise_result(request, child_id):
    """Submit exercise result"""
    assignment_id = request.data.get('assignment_id')
    exercise_id = request.data.get('exercise_id')
    time_spent = request.data.get('time_spent', 0)
    num_correct = request.data.get('num_correct', 0)
    num_incorrect = request.data.get('num_incorrect', 0)

    try:
        assignment = Assignment.objects.get(id=assignment_id)
        exercise = Exercise.objects.get(id=exercise_id)

        # Calculate accuracy
        total = num_correct + num_incorrect
        accuracy = (num_correct / total * 100) if total > 0 else 0

        result = Exercise_Result.objects.create(
            assignment=assignment,
            exercise=exercise,
            time_spent=time_spent,
            num_correct=num_correct,
            num_incorrect=num_incorrect,
            accuracy=accuracy,
            completed_at=timezone.now()
        )

        # Award coins based on performance
        profile = assignment.assigned_to
        coins_earned = int(accuracy / 10)  # 1 coin per 10% accuracy
        profile.coins += coins_earned
        profile.streak += 1
        profile.save()

        # Notify parent/therapist: child completed exercise
        if coins_earned > 0:
            try:
                from ..models import User_Profile, Notification
                user_profiles = User_Profile.objects.filter(user=assignment.assigned_by)
                for up in user_profiles:
                    if up.profile.profile_type in ('parent', 'therapist'):
                        Notification.objects.create(
                            recipient=up.profile,
                            notification_type='coins_earned',
                            title=f'{profile.name} earned {coins_earned} coins!',
                            message=f'{profile.name} completed "{exercise.title}" '
                                   f'with {accuracy:.0f}% accuracy and earned {coins_earned} coins!'
                        )
            except Exception:
                pass  # Don't fail if notification creation fails

        serializer = Exercise_ResultSerializer(result)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    except (Assignment.DoesNotExist, Exercise.DoesNotExist) as e:
        return Response({'error': f'Object not found: {e}'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def submit_question_result(request, child_id, question_id):
    """Submit question result"""
    exercise_result_id = request.data.get('exercise_result_id')
    time_spent = request.data.get('time_spent', 0)
    num_correct = request.data.get('num_correct', 0)
    num_incorrect = request.data.get('num_incorrect', 0)
    
    try:
        from ..models import Question
        question = Question.objects.get(id=question_id)
        exercise_result = Exercise_Result.objects.get(id=exercise_result_id)
        
        result = Question_Result.objects.create(
            exercise_result=exercise_result,
            question=question,
            time_spent=time_spent,
            num_correct=num_correct,
            num_incorrect=num_incorrect
        )
        
        serializer = Question_ResultSerializer(result)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    except (Question.DoesNotExist, Exercise_Result.DoesNotExist) as e:
        return Response({'error': f'Object not found: {e}'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_all_results(request, child_id):
    """Get all exercise results for a child"""
    try:
        profile = Profile.objects.get(id=child_id)
        assignments = Assignment.objects.filter(assigned_to=profile)
        results = Exercise_Result.objects.filter(assignment__in=assignments)
        serializer = Exercise_ResultSerializer(results, many=True)
        return Response(serializer.data)
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)
