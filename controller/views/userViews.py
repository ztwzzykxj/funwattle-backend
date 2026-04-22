from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import User
from ..serializers import UserSerializer


@api_view(['POST'])
def create_user(request):
    """Register new user"""
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def get_user(request, user_id):
    """Get user by ID"""
    try:
        user = User.objects.get(id=user_id)
        serializer = UserSerializer(user)
        return Response(serializer.data)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def subscribe_user(request):
    """Manage subscription"""
    user_id = request.data.get('user_id')
    subscription_type = request.data.get('subscription_type')
    subscription_end = request.data.get('subscription_end')
    
    try:
        user = User.objects.get(id=user_id)
        user.subscription_type = subscription_type
        if subscription_end:
            user.subscription_end = subscription_end
        user.save()
        serializer = UserSerializer(user)
        return Response(serializer.data)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
