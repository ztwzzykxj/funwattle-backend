from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models_unit3 import Unit3Session, Unit3ExerciseResult, WordProduction, WordChainAttempt, Unit3Progress
from ..serializers_unit3 import (
    Unit3SessionSerializer, 
    Unit3ProgressSerializer,
    WordProductionSerializer,
    WordChainAttemptSerializer
)
from ..assessment_utils import whisper_transcribe, assess_target

@api_view(['GET', 'POST'])
def unit3_progress(request, profile_id):
    """Get or update Unit 3 progress for a child"""
    if request.method == 'GET':
        progress, _ = Unit3Progress.objects.get_or_create(child_profile_id=profile_id)
        serializer = Unit3ProgressSerializer(progress)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        data = request.data
        progress, _ = Unit3Progress.objects.get_or_create(child_profile_id=profile_id)
        
        # Update session result
        session_num = data.get('session_number')
        session, created = Unit3Session.objects.update_or_create(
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
            avg_accuracy = sum(s.accuracy for s in Unit3Session.objects.filter(child_profile_id=profile_id)) / 5
            if avg_accuracy >= 0.80:
                progress.mastery_achieved = True
                progress.unlocked_units = [4]  # Unlock Unit 4 (Phrases)
        
        progress.save()
        
        return Response({
            'progress': Unit3ProgressSerializer(progress).data, 
            'session': Unit3SessionSerializer(session).data
        })


@api_view(['POST'])
def submit_word(request):
    """Submit a word production for AI assessment"""
    data = request.data
    production = WordProduction.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        word=data.get('word', ''),
        audio_url=data.get('audio_url'),
        duration_ms=data.get('duration_ms', 0),
        ai_assessment=data.get('ai_assessment', {}),
    )
    return Response(WordProductionSerializer(production).data)


@api_view(['POST'])
def assess_word(request):
    """
    Assess a child's word pronunciation using STT (Whisper).

    Accepts multipart/form-data:
      file           — audio file (m4a/mp3/wav)
      word           — target word to check (e.g. 'sun', 'sock')
      profile_id     — child's profile UUID

    Returns: recognized_text, is_correct, confidence, feedback
    """
    if 'file' not in request.FILES:
        return Response(
            {'error': 'No audio file provided'},
            status=status.HTTP_400_BAD_REQUEST
        )

    target_word = request.data.get('word', '').strip().lower()
    audio_file = request.FILES['file']

    audio_bytes = b''
    for chunk in audio_file.chunks():
        audio_bytes += chunk
    
    print(f'[DEBUG] Audio file size: {len(audio_bytes)} bytes, name: {audio_file.name}')
    print(f'[DEBUG] Target word: {target_word}')

    recognized_text = whisper_transcribe(audio_bytes)
    print(f'[DEBUG] Whisper result: {repr(recognized_text)}')
    is_correct, confidence, feedback = assess_target(recognized_text, target_word, 'word')

    return Response({
        'recognized_text': recognized_text or "(could not transcribe)",
        'target_word': target_word,
        'is_correct': is_correct,
        'confidence': confidence,
        'feedback': feedback,
        'coins_earned': 1 if is_correct else 0,
    })


@api_view(['POST'])
def submit_word_chain(request):
    """Submit a word chain attempt"""
    data = request.data
    attempt = WordChainAttempt.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        chain_words=data.get('chain_words', []),
        words_correct=data.get('words_correct', 0),
        accuracy=data.get('accuracy', 0.0),
    )
    return Response(WordChainAttemptSerializer(attempt).data)


@api_view(['GET'])
def get_word_targets(request, profile_id):
    """Get the word targets for a child's current Unit 3 session"""
    try:
        progress = Unit3Progress.objects.get(child_profile_id=profile_id)
        current_session = progress.current_session
        
        # Session word targets
        word_map = {
            1: ['sun', 'sip', 'sock', 'sand', 'soap'],
            2: ['seal', 'seed', 'star', 'sit', 'sail'],
            3: ['snake', 'snow', 'snail', 'snack', 'snap'],
            4: ['soap', 'sock', 'sun', 'sand', 'star'],
            5: ['sip', 'sit', 'sand', 'sock', 'sun'],
        }
        
        return Response({
            'session': current_session,
            'words': word_map.get(current_session, ['sun', 'sip', 'sock'])
        })
    except Unit3Progress.DoesNotExist:
        return Response({
            'session': 1,
            'words': ['sun', 'sip', 'sock', 'sand', 'soap']
        })
