from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from ..models_unit1 import Unit1Session, Unit1ExerciseResult, SoundProduction, Unit1Progress
from ..serializers_unit1 import Unit1SessionSerializer, Unit1ProgressSerializer

@api_view(['GET', 'POST'])
def unit1_progress(request, profile_id):
    """Get or update Unit 1 progress for a child"""
    if request.method == 'GET':
        progress, _ = Unit1Progress.objects.get_or_create(child_profile_id=profile_id)
        serializer = Unit1ProgressSerializer(progress)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        data = request.data
        progress, _ = Unit1Progress.objects.get_or_create(child_profile_id=profile_id)
        
        # Update session result
        session_num = data.get('session_number')
        session, created = Unit1Session.objects.update_or_create(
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
            avg_accuracy = sum(s.accuracy for s in Unit1Session.objects.filter(child_profile_id=profile_id)) / 5
            if avg_accuracy >= 0.80:
                progress.mastery_achieved = True
                progress.unlocked_units = [2]  # Unlock Unit 2
        
        progress.save()
        
        return Response({'progress': Unit1ProgressSerializer(progress).data, 'session': Unit1SessionSerializer(session).data})

@api_view(['POST'])
def submit_sound_production(request):
    """Submit a sound production for AI assessment"""
    data = request.data
    production = SoundProduction.objects.create(
        child_profile_id=data.get('child_profile_id'),
        exercise_id=data.get('exercise_result_id'),
        audio_url=data.get('audio_url'),
        duration_ms=data.get('duration_ms', 0),
        ai_assessment=data.get('ai_assessment', {}),
    )
    return Response(SoundProductionSerializer(production).data)

@api_view(['POST'])
def assess_sound(request):
    """
    Assess a child's /s/ sound isolation using Whisper STT.
    Level: 'isolation' - single /s/ sound (Unit 1).

    Accepts multipart/form-data:
      file       — audio file (m4a/mp3/wav)
      profile_id — child's profile UUID

    Returns: recognized_text, is_correct, confidence, feedback
    """
    from rest_framework import status
    from ..assessment_utils import whisper_transcribe, assess_sound_isolation

    if 'file' not in request.FILES:
        return Response({'error': 'No audio file provided'}, status=status.HTTP_400_BAD_REQUEST)

    audio_file = request.FILES['file']
    audio_bytes = b''
    for chunk in audio_file.chunks():
        audio_bytes += chunk

    recognized_text = whisper_transcribe(audio_bytes)
    is_correct, confidence, feedback = assess_sound_isolation(recognized_text)

    return Response({
        'recognized_text': recognized_text or "(could not transcribe)",
        'is_correct': is_correct,
        'confidence': confidence,
        'feedback': feedback,
        'coins_earned': 1 if is_correct else 0,
    })
