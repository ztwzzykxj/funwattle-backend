from rest_framework import serializers
from .models import (
    User, Profile, User_Profile,
    Learning_Unit, Exercise, Question,
    Assignment, Exercise_Result, Question_Result,
    Question_Embedding, Child_Embedding, Rag_Context,
    Mascot_Item, Inventory,
    Chat_Room, Chat_Message, Notification
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = '__all__'


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = '__all__'


class User_ProfileSerializer(serializers.ModelSerializer):
    profile_details = ProfileSerializer(source='profile', read_only=True)
    
    class Meta:
        model = User_Profile
        fields = ['user', 'profile', 'profile_details', 'created_at']


class Learning_UnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Learning_Unit
        fields = '__all__'


class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = '__all__'


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = '__all__'


class AssignmentSerializer(serializers.ModelSerializer):
    learning_unit_details = Learning_UnitSerializer(source='learning_unit', read_only=True)
    
    class Meta:
        model = Assignment
        fields = '__all__'


class Exercise_ResultSerializer(serializers.ModelSerializer):
    exercise_details = ExerciseSerializer(source='exercise', read_only=True)
    
    class Meta:
        model = Exercise_Result
        fields = '__all__'


class Question_ResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question_Result
        fields = '__all__'


class Question_EmbeddingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question_Embedding
        fields = '__all__'


class Child_EmbeddingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Child_Embedding
        fields = '__all__'


class Rag_ContextSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rag_Context
        fields = '__all__'


class Mascot_ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mascot_Item
        fields = '__all__'


class InventorySerializer(serializers.ModelSerializer):
    mascot_item_details = Mascot_ItemSerializer(source='mascot_item', read_only=True)
    
    class Meta:
        model = Inventory
        fields = '__all__'


class NotificationSerializer(serializers.ModelSerializer):
    recipient_details = ProfileSerializer(source='recipient', read_only=True)

    class Meta:
        model = Notification
        fields = '__all__'


class Chat_RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chat_Room
        fields = '__all__'


class Chat_MessageSerializer(serializers.ModelSerializer):
    sender_details = ProfileSerializer(source='sender', read_only=True)

    class Meta:
        model = Chat_Message
        fields = '__all__'
