from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models_unit2 import Unit2Session, Unit2ExerciseResult, SyllableProduction, RhythmAttempt, Unit2Progress
from ..serializers_unit2 import (
    Unit2SessionSerializer, 
    Unit2ProgressSerializer,
    SyllableProductionSerializer,
    RhythmAttemptSerializer
)

@api_view(['GET', 'POST'])
def unit2_progress(request, profile_id):
    """Get or update Unit 2 progress for a child"""
    if request.method == 'GET':
        progress, _ = Unit2Progress.objects.get_or_create(child_profile_id=profile_id)
        serializer = Unit2ProgressSerializer(progress)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        data = request.data
        progress, _ = Unit2Progress.objects.get_or_create(child_profile_id=profile_id)
        
        # Update session result
        session_num = data.get('session_number')
        session, created = Unit2Session.objects.update_or_create(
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
            avg_accuracy = sum(s.accuracy for s in Unit2Session.objects.filter(child_profile_id=profile_id)) / 5
            if avg_accuracy >= 0.80:
                progress.mastery_achieved = True
                progress.unlocked_units = [3]  # Unlock Unit 3
        
        progress.save()
        
        return Response({
            'progress': Unit2ProgressSerializer(progress).data, 
            'session': Unit2SessionSerializer(session).data
        })


@api_view(['POST'])
def submit_syllable(request):
    """Submit a syllable production for AI assessment"""
    data = request.data
    production = SyllableProduction.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        syllable=data.get('syllable', ''),
        audio_url=data.get('audio_url'),
        duration_ms=data.get('duration_ms', 0),
        ai_assessment=data.get('ai_assessment', {}),
    )
    return Response(SyllableProductionSerializer(production).data)


@api_view(['POST'])
def submit_rhythm_attempt(request):
    """Submit a rhythm game attempt"""
    data = request.data
    attempt = RhythmAttempt.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        pattern=data.get('pattern', ''),
        beats_matched=data.get('beats_matched', 0),
        accuracy=data.get('accuracy', 0.0),
    )
    return Response(RhythmAttemptSerializer(attempt).data)


@api_view(['GET'])
def get_syllable_targets(request, profile_id):
    """Get the syllable targets for a child's current Unit 2 session"""
    try:
        progress = Unit2Progress.objects.get(child_profile_id=profile_id)
        current_session = progress.current_session
        
        # Session 1: sa, see | Session 2: so, su | Session 3: all
        syllable_map = {
            1: ['sa', 'see'],
            2: ['so', 'su'],
            3: ['sa', 'see', 'so', 'su', 'si'],
            4: ['sa', 'see', 'so', 'su', 'si'],
            5: ['sa', 'see', 'so', 'su', 'si'],
        }
        
        return Response({
            'session': current_session,
            'syllables': syllable_map.get(current_session, ['sa', 'see'])
        })
    except Unit2Progress.DoesNotExist:
        return Response({
            'session': 1,
            'syllables': ['sa', 'see']
        })

@api_view(['POST'])
def assess_syllable(request):
    """
    Assess a child's syllable production using Whisper STT.
    Level: 'syllable' - /s/ + vowel (Unit 2), e.g. 'sa', 'see', 'so'.

    Accepts multipart/form-data:
      file       — audio file (m4a/mp3/wav)
      syllable   — target syllable to check (e.g. 'sa', 'see')
      profile_id — child's profile UUID

    Returns: recognized_text, is_correct, confidence, feedback
    """
    from rest_framework import status
    from ..assessment_utils import whisper_transcribe, assess_syllable_unit2

    if 'file' not in request.FILES:
        return Response({'error': 'No audio file provided'}, status=status.HTTP_400_BAD_REQUEST)

    target_syllable = request.data.get('syllable', '').strip().lower()
    audio_file = request.FILES['file']
    audio_bytes = b''
    for chunk in audio_file.chunks():
        audio_bytes += chunk

    recognized_text = whisper_transcribe(audio_bytes)
    is_correct, confidence, feedback = assess_syllable_unit2(recognized_text, target_syllable)

    return Response({
        'recognized_text': recognized_text or "(could not transcribe)",
        'target_syllable': target_syllable,
        'is_correct': is_correct,
        'confidence': confidence,
        'feedback': feedback,
        'coins_earned': 1 if is_correct else 0,
    })
