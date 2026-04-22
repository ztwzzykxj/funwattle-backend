from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import Assignment, Learning_Unit, Profile, User, Notification
from ..serializers import AssignmentSerializer
from django.utils import timezone


def _create_notification(recipient, notification_type, title, message):
    """Helper to create a notification."""
    Notification.objects.create(
        recipient=recipient,
        notification_type=notification_type,
        title=title,
        message=message
    )


@api_view(['POST'])
def create_assignment(request):
    """Assign learning unit to child"""
    learning_unit_id = request.data.get('learning_unit_id')
    assigned_to_id = request.data.get('assigned_to')
    assigned_by_id = request.data.get('assigned_by')
    participation_type = request.data.get('participation_type', 'required')
    due_date = request.data.get('due_date')
    num_question_attempts = request.data.get('num_question_attempts', 3)

    try:
        learning_unit = Learning_Unit.objects.get(id=learning_unit_id)
        assigned_to = Profile.objects.get(id=assigned_to_id)
        assigned_by = User.objects.get(id=assigned_by_id)
    except (Learning_Unit.DoesNotExist, Profile.DoesNotExist, User.DoesNotExist) as e:
        return Response({'error': f'Object not found: {e}'}, status=status.HTTP_404_NOT_FOUND)

    assignment = Assignment.objects.create(
        learning_unit=learning_unit,
        assigned_to=assigned_to,
        assigned_by=assigned_by,
        participation_type=participation_type,
        due_date=due_date,
        num_question_attempts=num_question_attempts
    )

    # Notify child: task assigned
    _create_notification(
        recipient=assigned_to,
        notification_type='task_assigned',
        title=f'New Task: {learning_unit.title}',
        message=f'You have been assigned "{learning_unit.title}" by your caregiver. '
               f'Start practicing now!'
    )

    # Notify assigned_by user (parent/therapist) via their profiles
    try:
        from ..models import User_Profile
        user_profiles = User_Profile.objects.filter(user=assigned_by)
        for up in user_profiles:
            if up.profile.profile_type in ('parent', 'therapist'):
                _create_notification(
                    recipient=up.profile,
                    notification_type='task_assigned',
                    title=f'Task Assigned to {assigned_to.name}',
                    message=f'You assigned "{learning_unit.title}" to {assigned_to.name}.'
                )
    except Exception:
        pass  # Don't fail if notification creation fails

    serializer = AssignmentSerializer(assignment)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def list_assignments(request, child_id):
    """Get child's assignments"""
    try:
        profile = Profile.objects.get(id=child_id)
        assignments = Assignment.objects.filter(assigned_to=profile)
        serializer = AssignmentSerializer(assignments, many=True)
        return Response(serializer.data)
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
def unassign_learning_unit(request, child_id, learning_unit_id):
    """Unassign learning unit from child"""
    try:
        profile = Profile.objects.get(id=child_id)
        learning_unit = Learning_Unit.objects.get(id=learning_unit_id)
        assignment = Assignment.objects.get(
            assigned_to=profile,
            learning_unit=learning_unit
        )
        assignment.delete()
        return Response({'message': 'Assignment removed'}, status=status.HTTP_200_OK)
    except (Profile.DoesNotExist, Learning_Unit.DoesNotExist, Assignment.DoesNotExist) as e:
        return Response({'error': f'Object not found: {e}'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT'])
def complete_assignment(request, assignment_id):
    """Mark assignment as completed"""
    try:
        assignment = Assignment.objects.get(id=assignment_id)
        assignment.completed_at = timezone.now()
        assignment.save()

        # Notify parent/therapist: child completed a task
        try:
            from ..models import User_Profile
            user_profiles = User_Profile.objects.filter(user=assignment.assigned_by)
            for up in user_profiles:
                if up.profile.profile_type in ('parent', 'therapist'):
                    _create_notification(
                        recipient=up.profile,
                        notification_type='task_completed',
                        title=f'{assignment.assigned_to.name} completed a task!',
                        message=f'{assignment.assigned_to.name} completed "{assignment.learning_unit.title}". '
                               f'Great job!'
                    )
        except Exception:
            pass

        serializer = AssignmentSerializer(assignment)
        return Response(serializer.data)
    except Assignment.DoesNotExist:
        return Response({'error': 'Assignment not found'}, status=status.HTTP_404_NOT_FOUND)
