from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models_unit5 import Unit5Session, Unit5ExerciseResult, SentenceProduction, SentenceFillAttempt, SentenceBuildAttempt, Unit5Progress
from ..serializers_unit5 import (
    Unit5SessionSerializer, 
    Unit5ProgressSerializer,
    SentenceProductionSerializer,
    SentenceFillAttemptSerializer,
    SentenceBuildAttemptSerializer
)
from ..assessment_utils import whisper_transcribe, assess_target

@api_view(['GET', 'POST'])
def unit5_progress(request, profile_id):
    """Get or update Unit 5 progress for a child"""
    if request.method == 'GET':
        progress, _ = Unit5Progress.objects.get_or_create(child_profile_id=profile_id)
        serializer = Unit5ProgressSerializer(progress)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        data = request.data
        progress, _ = Unit5Progress.objects.get_or_create(child_profile_id=profile_id)
        
        # Update session result
        session_num = data.get('session_number')
        session, created = Unit5Session.objects.update_or_create(
            child_profile_id=profile_id,
            session_number=session_num,
            defaults={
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
            progress.total_stars_earned += session.score
        
        # Check for mastery (all 5 sessions complete with 80%+ accuracy)
        if len(progress.sessions_completed) == 5:
            avg_accuracy = sum(s.accuracy for s in Unit5Session.objects.filter(child_profile_id=profile_id)) / 5
            if avg_accuracy >= 0.80:
                progress.mastery_achieved = True
                progress.unlocked_units = [6]  # Unlock Unit 6 (Conversation)
        
        progress.save()
        
        return Response({
            'progress': Unit5ProgressSerializer(progress).data, 
            'session': Unit5SessionSerializer(session).data
        })


@api_view(['POST'])
def submit_sentence(request):
    """Submit a sentence production for AI assessment"""
    data = request.data
    production = SentenceProduction.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        sentence=data.get('sentence', ''),
        audio_url=data.get('audio_url'),
        duration_ms=data.get('duration_ms', 0),
        ai_assessment=data.get('ai_assessment', {}),
    )
    return Response(SentenceProductionSerializer(production).data)


@api_view(['POST'])
def assess_sentence(request):
    """
    Assess a child's sentence pronunciation using STT (Whisper).

    Accepts multipart/form-data:
      file           — audio file (m4a/mp3/wav)
      sentence       — target sentence to check (e.g. 'I see a sun')
      profile_id     — child's profile UUID

    Returns: recognized_text, is_correct, confidence, feedback
    """
    if 'file' not in request.FILES:
        return Response(
            {'error': 'No audio file provided'},
            status=status.HTTP_400_BAD_REQUEST
        )

    target_sentence = request.data.get('sentence', '').strip()
    audio_file = request.FILES['file']

    audio_bytes = b''
    for chunk in audio_file.chunks():
        audio_bytes += chunk

    recognized_text = whisper_transcribe(audio_bytes)
    is_correct, confidence, feedback = assess_target(recognized_text, target_sentence, 'sentence')

    return Response({
        'recognized_text': recognized_text or "(could not transcribe)",
        'target_sentence': target_sentence,
        'is_correct': is_correct,
        'confidence': confidence,
        'feedback': feedback,
        'coins_earned': 1 if is_correct else 0,
    })


@api_view(['POST'])
def submit_sentence_fill(request):
    """Submit a fill-in-the-blank attempt"""
    data = request.data
    attempt = SentenceFillAttempt.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        target_sentence=data.get('target_sentence', ''),
        filled_answer=data.get('filled_answer', ''),
        blank_word=data.get('blank_word', ''),
        is_correct=data.get('is_correct', False),
    )
    return Response(SentenceFillAttemptSerializer(attempt).data)


@api_view(['POST'])
def submit_sentence_build(request):
    """Submit a sentence building attempt"""
    data = request.data
    attempt = SentenceBuildAttempt.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        target_sentence=data.get('target_sentence', ''),
        built_sentence=data.get('built_sentence', ''),
        is_correct=data.get('is_correct', False),
        words_used=data.get('words_used', []),
    )
    return Response(SentenceBuildAttemptSerializer(attempt).data)


@api_view(['GET'])
def get_sentence_targets(request, profile_id):
    """Get the sentence targets for a child's current Unit 5 session"""
    try:
        progress = Unit5Progress.objects.get(child_profile_id=profile_id)
        current_session = progress.current_session
        
        # Session sentence targets
        sentence_map = {
            1: ['I see a sun', 'This is a star', 'I see a snake', 'This is my sock'],
            2: ['I sit on the seat', 'I wash with soap', 'The sun is bright', 'I like soup'],
            3: ['I see the snow', 'The sand is soft', 'I have a sock', 'The seal swims'],
            4: ['The sun is shining', 'I see a small star', 'The snake is long', 'I sit on sand'],
            5: ['The star is shining', 'I see the snow', 'This is my sun', 'I like to sit'],
        }
        
        return Response({
            'session': current_session,
            'sentences': sentence_map.get(current_session, ['I see a sun', 'This is a star'])
        })
    except Unit5Progress.DoesNotExist:
        return Response({
            'session': 1,
            'sentences': ['I see a sun', 'This is a star', 'I see a snake', 'This is my sock']
        })
