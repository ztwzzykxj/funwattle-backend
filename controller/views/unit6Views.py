from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models_unit6 import (
    Unit6Session, 
    Unit6ExerciseResult, 
    ConversationResponse, 
    StoryCompletion, 
    QAAttempt, 
    Unit6Progress
)
from ..serializers_unit6 import (
    Unit6SessionSerializer, 
    Unit6ProgressSerializer,
    ConversationResponseSerializer,
    StoryCompletionSerializer,
    QAAttemptSerializer
)

@api_view(['GET', 'POST'])
def unit6_progress(request, profile_id):
    """Get or update Unit 6 progress for a child"""
    if request.method == 'GET':
        progress, _ = Unit6Progress.objects.get_or_create(child_profile_id=profile_id)
        serializer = Unit6ProgressSerializer(progress)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        data = request.data
        progress, _ = Unit6Progress.objects.get_or_create(child_profile_id=profile_id)
        
        # Update session result
        session_num = data.get('session_number')
        topic = data.get('topic', '')
        session, created = Unit6Session.objects.update_or_create(
            child_profile_id=profile_id,
            session_number=session_num,
            defaults={
                'topic': topic,
                'completed': data.get('completed', False),
                'score': data.get('score', 0),
                'total_trials': data.get('total_trials', 0),
                'accuracy': data.get('accuracy', 0.0),
                'time_spent_seconds': data.get('time_spent_seconds', 0),
            }
        )
        
        # Update progress tracking
        if session.completed and session_num not in progress.sessions_completed:
            progress.sessions_completed = progress.sessions_completed + [session_num]
            progress.topics_covered = progress.topics_covered + [topic] if topic not in progress.topics_covered else progress.topics_covered
            progress.total_stars_earned += session.score
        
        # Check for mastery (all 5 sessions complete with 80%+ accuracy)
        if len(progress.sessions_completed) == 5:
            avg_accuracy = sum(s.accuracy for s in Unit6Session.objects.filter(child_profile_id=profile_id)) / 5
            if avg_accuracy >= 0.80:
                progress.mastery_achieved = True
                progress.program_complete = True  # All 6 units complete
        
        progress.save()
        
        return Response({
            'progress': Unit6ProgressSerializer(progress).data, 
            'session': Unit6SessionSerializer(session).data
        })


@api_view(['POST'])
def submit_conversation(request):
    """Submit a conversation response for AI assessment"""
    data = request.data
    response = ConversationResponse.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        audio_url=data.get('audio_url'),
        transcription=data.get('transcription'),
        duration_ms=data.get('duration_ms', 0),
        ai_assessment=data.get('ai_assessment', {}),
    )
    return Response(ConversationResponseSerializer(response).data)


@api_view(['POST'])
def submit_story_completion(request):
    """Submit a story completion attempt"""
    data = request.data
    attempt = StoryCompletion.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        story_prompt=data.get('story_prompt', ''),
        selected_word=data.get('selected_word', ''),
        correct_word=data.get('correct_word', ''),
        is_correct=data.get('is_correct', False),
    )
    return Response(StoryCompletionSerializer(attempt).data)


@api_view(['POST'])
def submit_qa_attempt(request):
    """Submit a Q&A attempt"""
    data = request.data
    attempt = QAAttempt.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        question=data.get('question', ''),
        expected_answer=data.get('expected_answer', ''),
        child_answer=data.get('child_answer', ''),
        is_correct=data.get('is_correct', False),
    )
    return Response(QAAttemptSerializer(attempt).data)


@api_view(['GET'])
def get_conversation_topics(request, profile_id):
    """Get the conversation topics for Unit 6"""
    try:
        progress = Unit6Progress.objects.get(child_profile_id=profile_id)
        current_session = progress.current_session
        
        # Session topics
        topic_map = {
            1: {'topic': 'greetings', 'title': 'Greetings', 'examples': ['Hello Kool!', 'How are you?']},
            2: {'topic': 'my_things', 'title': 'My Things', 'examples': ['My sock', 'My star']},
            3: {'topic': 'actions', 'title': 'Actions', 'examples': ['I see', 'I am sitting']},
            4: {'topic': 'feelings', 'title': 'Feelings', 'examples': ['I am happy', 'I feel sunny']},
            5: {'topic': 'storytime', 'title': 'Story Time', 'examples': ['Once I saw...', 'The sun was...']},
        }
        
        return Response({
            'session': current_session,
            'topic': topic_map.get(current_session, topic_map[1])
        })
    except Unit6Progress.DoesNotExist:
        return Response({
            'session': 1,
            'topic': {'topic': 'greetings', 'title': 'Greetings', 'examples': ['Hello Kool!', 'How are you?']}
        })


@api_view(['GET'])
def get_program_completion(request, profile_id):
    """Check if child has completed all 6 units"""
    try:
        progress = Unit6Progress.objects.get(child_profile_id=profile_id)
        
        # Check all units mastery
        all_units_mastered = all([
            progress.mastery_achieved,  # Unit 6 specifically
        ])
        
        return Response({
            'program_complete': progress.program_complete,
            'all_units_mastered': all_units_mastered,
            'total_stars': progress.total_stars_earned,
            'units_completed': len(progress.sessions_completed),
        })
    except Unit6Progress.DoesNotExist:
        return Response({
            'program_complete': False,
            'all_units_mastered': False,
            'total_stars': 0,
            'units_completed': 0,
        })
