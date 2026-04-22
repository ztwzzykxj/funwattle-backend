"""
Auth views for FunWattle API
Provides /auth/login/, /auth/register/, /auth/profile/ endpoints
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from ..models import User, Profile, User_Profile
from ..serializers import UserSerializer, ProfileSerializer
import uuid


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """
    Register new user (parent/therapist)
    POST /auth/register/
    Body: { email, password, user_type }
    """
    email = request.data.get('email')
    password = request.data.get('password')
    user_type = request.data.get('user_type', 'parent')
    
    if not email or not password:
        return Response(
            {'error': 'Email and password are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    if User.objects.filter(email=email).exists():
        return Response(
            {'error': 'User with this email already exists'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    user = User.objects.create(
        email=email,
        user_type=user_type,
        subscription_type='free_trial'
    )
    
    serializer = UserSerializer(user)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    Login user
    POST /auth/login/
    Body: { email, password }
    Returns: { user_id, email, user_type, token }
    """
    email = request.data.get('email')
    password = request.data.get('password')
    
    if not email or not password:
        return Response(
            {'error': 'Email and password are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response(
            {'error': 'Invalid credentials'}, 
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    token = str(uuid.uuid4())
    
    return Response({
        'user_id': str(user.id),
        'email': user.email,
        'user_type': user.user_type,
        'subscription_type': user.subscription_type,
        'token': token
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    """
    Get current user's profiles
    GET /auth/profile/
    """
    user_id = request.headers.get('X-User-Id')
    
    if not user_id:
        return Response(
            {'error': 'User ID required in X-User-Id header'}, 
            status=status.HTTP_401_UNAUTHORIZED
        )
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    user_profiles = User_Profile.objects.filter(user=user)
    profiles = [up.profile for up in user_profiles]
    
    serializer = ProfileSerializer(profiles, many=True)
    return Response({
        'user': UserSerializer(user).data,
        'profiles': serializer.data
    })


@api_view(['POST'])
@permission_classes([AllowAny])
def create_child_profile(request):
    """
    Create a child profile under a parent/therapist
    POST /auth/profile/create/
    Body: { user_id, name, pin }
    """
    import bcrypt
    
    user_id = request.data.get('user_id')
    name = request.data.get('name')
    pin = request.data.get('pin')
    
    if not user_id or not name:
        return Response(
            {'error': 'User ID and name are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response(
            {'error': 'User not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    pin_hash = None
    if pin:
        pin_hash = bcrypt.hashpw(pin.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    profile = Profile.objects.create(
        profile_type='child',
        name=name,
        pin_hash=pin_hash
    )
    
    User_Profile.objects.create(user=user, profile=profile)
    
    serializer = ProfileSerializer(profile)
    return Response(serializer.data, status=status.HTTP_201_CREATED)
