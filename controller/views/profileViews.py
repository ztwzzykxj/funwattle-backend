from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import User, Profile, User_Profile
from ..serializers import ProfileSerializer, User_ProfileSerializer
import bcrypt


@api_view(['POST'])
def create_profile(request):
    """Create profile (parent/therapist/child)"""
    user_id = request.data.get('user_id')
    name = request.data.get('name')
    profile_type = request.data.get('profile_type')
    pin_hash = request.data.get('pin_hash')
    child_details = request.data.get('child_details')
    
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    
    profile = Profile.objects.create(
        profile_type=profile_type,
        name=name,
        pin_hash=pin_hash,
        child_details=child_details
    )
    
    # Link user and profile
    User_Profile.objects.create(user=user, profile=profile)
    
    serializer = ProfileSerializer(profile)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def list_profiles(request, user_id):
    """Get user's profiles"""
    try:
        user = User.objects.get(id=user_id)
        user_profiles = User_Profile.objects.filter(user=user)
        serializer = User_ProfileSerializer(user_profiles, many=True)
        return Response(serializer.data)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_profile(request, profile_id):
    """Get profile details"""
    try:
        profile = Profile.objects.get(id=profile_id)
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['PUT'])
def update_coins(request, profile_id):
    """Update coins"""
    try:
        profile = Profile.objects.get(id=profile_id)
        coins = request.data.get('coins')
        if coins is not None:
            profile.coins = coins
            profile.save()
        serializer = ProfileSerializer(profile)
        return Response(serializer.data)
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_coins(request, profile_id):
    """Get coin balance"""
    try:
        profile = Profile.objects.get(id=profile_id)
        return Response({'coins': profile.coins})
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def verify_pin(request, profile_id):
    """Verify child's PIN"""
    try:
        profile = Profile.objects.get(id=profile_id)
        pin = request.data.get('pin')
        
        if not profile.pin_hash:
            return Response({'valid': False, 'error': 'No PIN set'})
        
        valid = bcrypt.checkpw(pin.encode('utf-8'), profile.pin_hash.encode('utf-8'))
        return Response({'valid': valid})
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)
