"""
Notification views for FunWattle API
Provides endpoints for listing, creating, and managing notifications
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import Notification, Profile
from ..serializers import NotificationSerializer


@api_view(['GET'])
def list_notifications(request, profile_id):
    """
    Get all notifications for a profile
    GET /api/notification/<profile_id>/
    """
    try:
        profile = Profile.objects.get(id=profile_id)
        notifications = Notification.objects.filter(recipient=profile).order_by('-created_at')
        serializer = NotificationSerializer(notifications, many=True)
        return Response(serializer.data)
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def unread_count(request, profile_id):
    """
    Get unread notification count for a profile
    GET /api/notification/<profile_id>/unread_count/
    """
    try:
        profile = Profile.objects.get(id=profile_id)
        count = Notification.objects.filter(recipient=profile, read=False).count()
        return Response({'unread_count': count})
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT'])
def mark_as_read(request, notification_id):
    """
    Mark a notification as read
    PUT /api/notification/<notification_id>/read/
    """
    try:
        notification = Notification.objects.get(id=notification_id)
        notification.read = True
        notification.save()
        serializer = NotificationSerializer(notification)
        return Response(serializer.data)
    except Notification.DoesNotExist:
        return Response({'error': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT'])
def mark_all_read(request, profile_id):
    """
    Mark all notifications as read for a profile
    PUT /api/notification/<profile_id>/mark_all_read/
    """
    try:
        profile = Profile.objects.get(id=profile_id)
        updated = Notification.objects.filter(recipient=profile, read=False).update(read=True)
        return Response({'marked_read': updated})
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def create_notification(request):
    """
    Create a new notification
    POST /api/notification/create/
    Body: { recipient_id, notification_type, title, message }
    """
    recipient_id = request.data.get('recipient_id')
    notification_type = request.data.get('notification_type')
    title = request.data.get('title')
    message = request.data.get('message')

    if not all([recipient_id, notification_type, title, message]):
        return Response(
            {'error': 'recipient_id, notification_type, title, and message are required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        recipient = Profile.objects.get(id=recipient_id)
        notification = Notification.objects.create(
            recipient=recipient,
            notification_type=notification_type,
            title=title,
            message=message
        )
        serializer = NotificationSerializer(notification)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    except Profile.DoesNotExist:
        return Response({'error': 'Recipient profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
def delete_notification(request, notification_id):
    """
    Delete a notification
    DELETE /api/notification/<notification_id>/
    """
    try:
        notification = Notification.objects.get(id=notification_id)
        notification.delete()
        return Response({'message': 'Notification deleted'}, status=status.HTTP_200_OK)
    except Notification.DoesNotExist:
        return Response({'error': 'Notification not found'}, status=status.HTTP_404_NOT_FOUND)
