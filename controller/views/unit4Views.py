from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models_unit4 import Unit4Session, Unit4ExerciseResult, PhraseProduction, PhraseMatchAttempt, PhraseBuildAttempt, Unit4Progress
from ..serializers_unit4 import (
    Unit4SessionSerializer, 
    Unit4ProgressSerializer,
    PhraseProductionSerializer,
    PhraseMatchAttemptSerializer,
    PhraseBuildAttemptSerializer
)
from ..assessment_utils import whisper_transcribe, assess_target

@api_view(['GET', 'POST'])
def unit4_progress(request, profile_id):
    """Get or update Unit 4 progress for a child"""
    if request.method == 'GET':
        progress, _ = Unit4Progress.objects.get_or_create(child_profile_id=profile_id)
        serializer = Unit4ProgressSerializer(progress)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        data = request.data
        progress, _ = Unit4Progress.objects.get_or_create(child_profile_id=profile_id)
        
        # Update session result
        session_num = data.get('session_number')
        session, created = Unit4Session.objects.update_or_create(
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
            avg_accuracy = sum(s.accuracy for s in Unit4Session.objects.filter(child_profile_id=profile_id)) / 5
            if avg_accuracy >= 0.80:
                progress.mastery_achieved = True
                progress.unlocked_units = [5]  # Unlock Unit 5 (Sentences)
        
        progress.save()
        
        return Response({
            'progress': Unit4ProgressSerializer(progress).data, 
            'session': Unit4SessionSerializer(session).data
        })


@api_view(['POST'])
def submit_phrase(request):
    """Submit a phrase production for AI assessment"""
    data = request.data
    production = PhraseProduction.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        phrase=data.get('phrase', ''),
        audio_url=data.get('audio_url'),
        duration_ms=data.get('duration_ms', 0),
        ai_assessment=data.get('ai_assessment', {}),
    )
    return Response(PhraseProductionSerializer(production).data)


@api_view(['POST'])
def assess_phrase(request):
    """
    Assess a child's phrase pronunciation using STT (Whisper).

    Accepts multipart/form-data:
      file           — audio file (m4a/mp3/wav)
      phrase         — target phrase to check (e.g. 'big sun', 'red sock')
      profile_id     — child's profile UUID

    Returns: recognized_text, is_correct, confidence, feedback
    """
    if 'file' not in request.FILES:
        return Response(
            {'error': 'No audio file provided'},
            status=status.HTTP_400_BAD_REQUEST
        )

    target_phrase = request.data.get('phrase', '').strip()
    audio_file = request.FILES['file']

    audio_bytes = b''
    for chunk in audio_file.chunks():
        audio_bytes += chunk

    recognized_text = whisper_transcribe(audio_bytes)
    is_correct, confidence, feedback = assess_target(recognized_text, target_phrase, 'phrase')

    return Response({
        'recognized_text': recognized_text or "(could not transcribe)",
        'target_phrase': target_phrase,
        'is_correct': is_correct,
        'confidence': confidence,
        'feedback': feedback,
        'coins_earned': 1 if is_correct else 0,
    })


@api_view(['POST'])
def submit_phrase_match(request):
    """Submit a phrase match attempt"""
    data = request.data
    attempt = PhraseMatchAttempt.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        target_phrase=data.get('target_phrase', ''),
        selected_phrase=data.get('selected_phrase', ''),
        is_correct=data.get('is_correct', False),
    )
    return Response(PhraseMatchAttemptSerializer(attempt).data)


@api_view(['POST'])
def submit_phrase_build(request):
    """Submit a phrase building attempt"""
    data = request.data
    attempt = PhraseBuildAttempt.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        target_phrase=data.get('target_phrase', ''),
        built_phrase=data.get('built_phrase', ''),
        is_correct=data.get('is_correct', False),
        words_used=data.get('words_used', []),
    )
    return Response(PhraseBuildAttemptSerializer(attempt).data)


@api_view(['GET'])
def get_phrase_targets(request, profile_id):
    """Get the phrase targets for a child's current Unit 4 session"""
    try:
        progress = Unit4Progress.objects.get(child_profile_id=profile_id)
        current_session = progress.current_session
        
        # Session phrase targets
        phrase_map = {
            1: ['big sun', 'red sock', 'hot soup', 'soft sand'],
            2: ['small star', 'sweet sip', 'sit here', 'sail boat'],
            3: ['sun is hot', 'soft sand', 'red sock', 'big sun'],
            4: ['small snake', 'soft seat', 'soap is clean', 'sweet sip'],
            5: ['soft snow', 'small star', 'sunny sky', 'hot soup'],
        }
        
        return Response({
            'session': current_session,
            'phrases': phrase_map.get(current_session, ['big sun', 'red sock', 'hot soup', 'soft sand'])
        })
    except Unit4Progress.DoesNotExist:
        return Response({
            'session': 1,
            'phrases': ['big sun', 'red sock', 'hot soup', 'soft sand']
        })
