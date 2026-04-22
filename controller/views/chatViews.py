from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models import Chat_Room, Chat_Message, Profile
from ..serializers import Chat_RoomSerializer, Chat_MessageSerializer


@api_view(['GET'])
def list_chat_rooms(request, profile_id):
    """Get chat rooms for a profile"""
    try:
        profile = Profile.objects.get(id=profile_id)
        rooms = Chat_Room.objects.filter(messenger_1=profile) | Chat_Room.objects.filter(messenger_2=profile)
        serializer = Chat_RoomSerializer(rooms, many=True)
        return Response(serializer.data)
    except Profile.DoesNotExist:
        return Response({'error': 'Profile not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def create_chat_room(request):
    """Create a new chat room"""
    messenger_1_id = request.data.get('messenger_1')
    messenger_2_id = request.data.get('messenger_2')
    child_id = request.data.get('child')
    room_name = request.data.get('room_name')
    
    try:
        messenger_1 = Profile.objects.get(id=messenger_1_id)
        messenger_2 = Profile.objects.get(id=messenger_2_id)
        child = Profile.objects.get(id=child_id)
        
        room = Chat_Room.objects.create(
            messenger_1=messenger_1,
            messenger_2=messenger_2,
            child=child,
            room_name=room_name
        )
        
        serializer = Chat_RoomSerializer(room)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    except Profile.DoesNotExist as e:
        return Response({'error': f'Profile not found: {e}'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def list_messages(request, chat_room_id):
    """Get messages in a chat room"""
    try:
        room = Chat_Room.objects.get(id=chat_room_id)
        messages = Chat_Message.objects.filter(chat_room=room).order_by('timestamp')
        serializer = Chat_MessageSerializer(messages, many=True)
        return Response(serializer.data)
    except Chat_Room.DoesNotExist:
        return Response({'error': 'Chat room not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def send_message(request, chat_room_id):
    """Send a message to a chat room"""
    sender_id = request.data.get('sender')
    message_content = request.data.get('message_content')
    
    try:
        room = Chat_Room.objects.get(id=chat_room_id)
        sender = Profile.objects.get(id=sender_id)
        
        message = Chat_Message.objects.create(
            chat_room=room,
            sender=sender,
            message_content=message_content
        )
        
        serializer = Chat_MessageSerializer(message)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    except (Chat_Room.DoesNotExist, Profile.DoesNotExist) as e:
        return Response({'error': f'Object not found: {e}'}, status=status.HTTP_404_NOT_FOUND)
