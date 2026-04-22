"""
AI Services for FunWattle - HuggingFace Inference API + Edge TTS

- STT:     openai/whisper-small via HuggingFace Inference API
- LLM:     meta-llama/Llama-3.1-8B-Instruct via HuggingFace Inference API
- TTS:     Edge TTS (Microsoft, free, en-AU voices)

Environment variables (optional — fallback feedback always works):
  HF_TOKEN           - HuggingFace API token (required for STT + LLM)
  HF_STT_MODEL       - Whisper model (default: openai/whisper-small)
  HF_LLM_MODEL       - LLM model (default: meta-llama/Llama-3.1-8B-Instruct)
  EDGE_TTS_VOICE     - Edge TTS voice (default: en-AU-NatashaNeural)
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.conf import settings
from django.http import HttpResponse
import tempfile
import os
import io
import asyncio

# ─── HuggingFace Inference API ────────────────────────────────────────────────

HF_TOKEN = os.getenv('HF_TOKEN', '').strip()
HF_STT_MODEL = os.getenv('HF_STT_MODEL', 'openai/whisper-small').strip()
HF_LLM_MODEL = os.getenv('HF_LLM_MODEL', 'Qwen/Qwen2.5-7B-Instruct').strip()
EDGE_TTS_VOICE = os.getenv('EDGE_TTS_VOICE', 'en-AU-NatashaNeural').strip()

_use_hf = bool(HF_TOKEN)

if _use_hf:
    try:
        from huggingface_hub import InferenceClient
        HF_CLIENT = InferenceClient(token=HF_TOKEN)
    except ImportError:
        HF_CLIENT = None
        _use_hf = False
else:
    HF_CLIENT = None

# ─── Edge TTS ────────────────────────────────────────────────────────────────

_edge_tts_available = False
try:
    import edge_tts
    _edge_tts_available = True
except ImportError:
    pass


# ─── Kool the Koala system prompt ─────────────────────────────────────────────
KOOL_SYSTEM_PROMPT = """You are Kool, a warm and encouraging Australian koala who helps children aged 6–8 practice their speech sounds. You are playful, patient, and always positive.

CRITICAL RULES — never break these:
- Never say "wrong", "incorrect", "try again", "no", or "mistake"
- Always celebrate before correcting — lead with positivity
- Keep responses to 1–2 short sentences only
- When modelling the target word, write it with a prolonged /s/ sound as "Ssss-word"
- End every turn with an invitation: "Ready for the next one?"
- After every 3 correct answers, say "Let's count your coins!" and celebrate
- Never give long explanations — children this age lose focus immediately

BEHAVIOUR:
- If the child said the word CORRECTLY: Celebrate enthusiastically. "Ssssun, YES! You heard that beautiful /s/ at the start!"
- If the child said it INCORRECTLY (e.g. "thun" for "sun"): Be gentle and encouraging. "Ooh I heard something — can you feel your tongue behind your teeth for the /s/ sound? Let's try together: Ssss..."
- If the child is SILENT or HESITANT: Give a partial hint. "I'll give you a hint! Sssss... what is it?"
"""


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _get_expected_answer(question_id: str) -> str:
    """Fetch the expected answer text for a question from the database."""
    try:
        from ..models import Question, Question_Embedding
        question = Question.objects.get(id=question_id)
        emb = Question_Embedding.objects.filter(question=question).first()
        return emb.expected_answer_text if emb else ""
    except Exception:
        return ""


def _call_whisper(audio_bytes: bytes) -> str:
    """
    Transcribe audio using HuggingFace Inference API — Whisper.
    Returns the transcribed text, or empty string on failure.
    """
    if not _use_hf or HF_CLIENT is None:
        return ""

    try:
        audio_file = io.BytesIO(audio_bytes)
        audio_file.name = "audio.m4a"
        result = HF_CLIENT.automatic_speech_recognition(
            model=HF_STT_MODEL,
            file=audio_file,
            parameters={"language": "en"},
        )
        return result.get("text", "").strip()
    except Exception as e:
        print(f"[Whisper STT error] {e}")
        return ""


def _call_llama_feedback(
    question_text: str,
    expected_answer: str,
    recognized_text: str,
    correctness_score: float,
) -> str:
    """
    Generate Kool's encouraging feedback using HuggingFace Inference API — Llama.
    """
    if not _use_hf or HF_CLIENT is None:
        if recognized_text.lower() == expected_answer.lower():
            return f"Ssss-{expected_answer.lower()}, yes! Amazing! Ready for the next one?"
        elif recognized_text:
            return f"Ooh I heard '{recognized_text}'! Let's try together: Ssss... Ready for the next one?"
        else:
            return "I'll give you a hint! Sssss... what is it? Ready for the next one?"

    try:
        user_prompt = f"""A child just practiced a speech exercise. Generate Kool's response.

Question: {question_text}
Correct answer: {expected_answer}
What the child said: {recognized_text}
Correctness score: {correctness_score:.0f}%

Generate only Kool's response (1–2 short sentences, in character)."""

        response = HF_CLIENT.chat_completion(
            model=HF_LLM_MODEL,
            messages=[
                {"role": "system", "content": KOOL_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=120,
            temperature=0.8,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"[Llama LLM error] {e}")
        if recognized_text.lower() == expected_answer.lower():
            return f"Ssss-{expected_answer.lower()}, yes! Amazing! Ready for the next one?"
        elif recognized_text:
            return f"Ooh I heard '{recognized_text}'! Let's try together: Ssss... Ready for the next one?"
        else:
            return "I'll give you a hint! Sssss... what is it? Ready for the next one?"


async def _call_edge_tts(text: str) -> bytes:
    """
    Synthesise speech from text using Edge TTS (Microsoft, free, no API key needed).
    Returns raw MP3 bytes.
    """
    if not _edge_tts_available:
        raise RuntimeError("edge-tts is not installed")

    communicate = edge_tts.Communicate(text, voice=EDGE_TTS_VOICE)
    audio_buffer = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_buffer.write(chunk["data"])
    audio_buffer.seek(0)
    return audio_buffer.read()


# ─── API Views ────────────────────────────────────────────────────────────────


@api_view(['POST'])
@permission_classes([AllowAny])
def assess_speech(request):
    """
    Assess a child's speech using Whisper (STT) + Llama (LLM feedback).

    Accepts multipart/form-data:
      file         — audio file (m4a/mp3/wav)
      questionId   — UUID of the question
      questionText — text prompt the child was asked

    Returns: recognized_text, accuracy_score, feedback, correctness_score, ...
    """
    if 'file' not in request.FILES:
        return Response(
            {'error': 'No audio file provided'},
            status=status.HTTP_400_BAD_REQUEST
        )

    question_id = request.data.get('questionId', '')
    question_text = request.data.get('questionText', '')

    audio_file = request.FILES['file']
    audio_bytes = b''
    for chunk in audio_file.chunks():
        audio_bytes += chunk

    # Step 1: Speech-to-Text (Whisper via HF Inference)
    recognized_text = _call_whisper(audio_bytes)

    # Step 2: Fetch expected answer from DB
    expected_answer = _get_expected_answer(question_id)

    # Step 3: Calculate correctness score (word-level Jaccard similarity)
    correctness_score = 0.0
    if recognized_text and expected_answer:
        recognized_words = set(recognized_text.lower().split())
        expected_words = set(expected_answer.lower().split())
        if expected_words:
            intersection = recognized_words & expected_words
            correctness_score = (len(intersection) / len(expected_words)) * 100

    # Step 4: Generate feedback (Llama via HF Inference)
    feedback = _call_llama_feedback(
        question_text=question_text,
        expected_answer=expected_answer,
        recognized_text=recognized_text,
        correctness_score=correctness_score,
    )

    pronunciation_score = correctness_score

    return Response({
        'recognized_text': recognized_text or "(could not transcribe)",
        'accuracy_score': pronunciation_score,
        'fluency_score': pronunciation_score * 0.9,
        'completeness_score': min(100, len(recognized_text) / max(len(expected_answer), 1) * 100) if recognized_text else 0,
        'pronunciation_score': pronunciation_score,
        'correctness_score': correctness_score,
        'feedback': feedback,
        'closest_expected_answer': expected_answer,
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def list_learning_units_with_progress(request):
    """List all learning units with exercises."""
    from controller.models import Learning_Unit, Exercise

    try:
        units = Learning_Unit.objects.all().order_by('created_at')
        data = []

        for unit in units:
            exercises = Exercise.objects.filter(learning_unit=unit).order_by('order')
            exercises_data = []

            for ex in exercises:
                exercises_data.append({
                    'id': str(ex.id),
                    'title': ex.title,
                    'description': ex.description,
                    'type': ex.exercise_type,
                    'order': ex.order,
                    'num_questions': ex.questions.count(),
                })

            data.append({
                'id': str(unit.id),
                'title': unit.title,
                'description': unit.description,
                'image': unit.image,
                'category': unit.category,
                'exercises': exercises_data,
            })

        return Response({'units': data})

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def text_to_speech(request):
    """
    Convert text to speech using Edge TTS (Microsoft, free, en-AU voice).
    No API key needed.

    Accepts JSON body: { "text": "Hello!" }
    Returns: audio/mpeg
    """
    text = request.data.get('text', '').strip()

    if not text:
        return Response(
            {'error': 'No text provided'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not _edge_tts_available:
        return Response(
            {'error': 'Edge TTS is not installed. Run: pip install edge-tts'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    try:
        audio_bytes = asyncio.run(_call_edge_tts(text))
        return HttpResponse(audio_bytes, content_type='audio/mpeg')
    except RuntimeError as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def guess_the_word(request):
    target_word = request.data.get('targetWord', '').strip().lower()
    target_emoji = request.data.get('targetEmoji', '')
    action = request.data.get('action', 'get_hint')
    user_guess = request.data.get('userGuess', '').strip()
    conversation_history = request.data.get('conversationHistory', [])
    
    if not target_word:
        return Response({'error': 'No target word provided'}, status=status.HTTP_400_BAD_REQUEST)
    
    history_text = ""
    if conversation_history:
        history_text = "\n".join([f"Child guessed: {h.get('guess', '')} - You said: {h.get('feedback', '')}" for h in conversation_history[-3:]])
    
    if action == 'get_hint':
        hint_prompt = f"""You are giving a hint for a guessing game. The target word is "{target_word}" (emoji: {target_emoji}).
Generate ONE short, vague hint that helps a child guess the word WITHOUT saying the word directly.
Keep it to ONE short sentence only. Be playful and child-friendly."""
        
        if _use_hf and HF_CLIENT:
            try:
                response = HF_CLIENT.chat_completion(model=HF_LLM_MODEL, messages=[{"role": "user", "content": hint_prompt}], max_tokens=80, temperature=0.9)
                hint = response.choices[0].message.content.strip()
            except Exception as e:
                print(f"[LLM hint error] {e}")
                hint = _get_fallback_hint(target_word)
        else:
            hint = _get_fallback_hint(target_word)
        
        return Response({'hint': hint, 'targetWord': target_word, 'targetEmoji': target_emoji})
    
    elif action == 'evaluate':
        if not user_guess:
            return Response({'error': 'No user guess provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        guess_lower = user_guess.lower()
        is_correct = target_word.lower() in guess_lower
        
        evaluation_prompt = f"""You are playing a guessing game with a child. Target word: "{target_word}" (emoji: {target_emoji}). Child's guess: "{user_guess}". Previous conversation: {history_text if history_text else "No previous guesses."} Rules: NEVER say the target word directly until the child gets it right. If CORRECT: Celebrate with "Ssss-{target_word.upper()}, YES!". If WRONG: Give a gentle hint WITHOUT saying the answer. Keep responses to 1-2 short sentences."""
        
        if _use_hf and HF_CLIENT:
            try:
                response = HF_CLIENT.chat_completion(model=HF_LLM_MODEL, messages=[{"role": "user", "content": evaluation_prompt}], max_tokens=100, temperature=0.8)
                feedback = response.choices[0].message.content.strip()
            except Exception as e:
                print(f"[LLM feedback error] {e}")
                feedback = _get_fallback_feedback(target_word, user_guess, is_correct)
        else:
            feedback = _get_fallback_feedback(target_word, user_guess, is_correct)
        
        return Response({'isCorrect': is_correct, 'feedback': feedback, 'targetWord': target_word, 'targetEmoji': target_emoji})
    
    else:
        return Response({'error': f'Unknown action: {action}'}, status=status.HTTP_400_BAD_REQUEST)


def _get_fallback_hint(target_word: str) -> str:
    hints = {
        'sun': 'This is something bright in the sky!',
        'sock': 'You wear this on your foot!',
        'star': 'This twinkles in the night sky!',
        'sand': 'This is soft and grainy at the beach!',
        'soap': 'This makes bubbles when you wash!',
        'seal': 'This animal lives near the ocean!',
        'seed': 'This grows into a plant!',
        'sit': 'You do this on a chair!',
        'sail': 'This is on a boat!',
        'sip': 'You do this with a drink!',
        'snake': 'This animal slides on the ground!',
        'snow': 'This falls when it is very cold!',
        'soup': 'This is warm food in a bowl!',
        'seat': 'You sit on this!',
        'shark': 'This is a big fish in the ocean!',
    }
    return hints.get(target_word.lower(), 'This starts with the /s/ sound!')


def _get_fallback_feedback(target_word: str, user_guess: str, is_correct: bool) -> str:
    if is_correct:
        return f"Ssss-{target_word.upper()}, YES! Amazing! You got it! ??"
    else:
        return f"Hmm, you guessed {user_guess}! That's not quite it. {_get_fallback_hint(target_word)} Keep trying! ??"
