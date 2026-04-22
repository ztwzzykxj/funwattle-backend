"""
Shared STT assessment utilities for Unit 3, 4, 5 speech evaluation.
Uses HuggingFace Whisper for speech-to-text.
"""
import os
import io
from difflib import SequenceMatcher


def whisper_transcribe(audio_bytes: bytes) -> str:
    """
    Transcribe audio using HuggingFace Whisper.
    Returns empty string if HF_TOKEN not configured or on error.
    """
    HF_TOKEN = os.getenv('HF_TOKEN', '').strip()
    if not HF_TOKEN:
        return ""

    try:
        from huggingface_hub import InferenceClient
        client = InferenceClient(token=HF_TOKEN)
        
        # Create a temporary file-like object
        import tempfile
        import os as os_module
        
        # Write bytes to a temporary file
        with tempfile.NamedTemporaryFile(suffix='.m4a', delete=False) as tmp_file:
            tmp_file.write(audio_bytes)
            tmp_path = tmp_file.name
        
        try:
            # Use 'audio' parameter instead of 'file'
            with open(tmp_path, 'rb') as f:
                result = client.automatic_speech_recognition(
                    model="openai/whisper-small",
                    audio=f,
                    parameters={"language": "en"},
                )
        finally:
            os_module.unlink(tmp_path)
            
        return result.get("text", "").strip()
    except Exception as e:
        print(f"[Whisper STT error] {e}")
        return ""


def word_similarity(a: str, b: str) -> float:
    """Return 0-1 similarity score between two words."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def all_words_present(recognized: str, target_words: list[str]) -> tuple[bool, float]:
    """
    Check if all target words are present in recognized text.
    Returns (all_present, partial_score).
    """
    recognized_lower = recognized.lower()
    found = 0
    for word in target_words:
        if word.lower() in recognized_lower:
            found += 1
        else:
            # Check for close match (e.g. "suns" vs "sun")
            for w in recognized_lower.split():
                if word_similarity(w, word) >= 0.8:
                    found += 1
                    break

    if found == len(target_words):
        return True, 1.0
    elif found > 0:
        return False, found / len(target_words)
    return False, 0.0


# ─── /s/ sound word variants (common childhood substitutions) ────────────────

S_VARIANTS = {
    'sun': ['thun', 'tun', 'shun', 'thun'],
    'sock': ['thock', 'talk', 'shock', 'thock'],
    'soup': ['thoup', 'toup', 'shoup', 'thoup'],
    'sea': ['thea', 'tea', 'shea', 'deea'],
    'seed': ['theed', 'deed', 'sheed', 'theed'],
    'sand': ['thand', 'tand', 'shand', 'thand'],
    'soap': ['thoap', 'toap', 'shoap', 'thoap'],
    'star': ['thtar', 'tar', 'shtar', 'thtar'],
    'seal': ['theal', 'teal', 'sheal', 'theal'],
    'snake': ['thnake', 'tnake', 'shnake', 'thnake'],
    'snow': ['thnow', 'tnow', 'shnow', 'thnow'],
    'snail': ['thnail', 'tnail', 'shnail', 'thnail'],
    'snack': ['thnack', 'tnack', 'shnack', 'thnack'],
    'seat': ['theat', 'teat', 'sheat', 'theat'],
    'sail': ['thail', 'tail', 'shail', 'thail'],
    'smile': ['thmile', 'tmile', 'shmile', 'thmile'],
}


def contains_s_substitution(recognized_word: str) -> bool:
    """Check if a word looks like an /s/ substitution."""
    w = recognized_word.lower().strip('.,!?')
    return w in S_VARIANTS.get(w, []) or any(
        w in variants for variants in S_VARIANTS.values()
    )


def build_feedback(target: str, recognized: str, is_correct: bool, level: str) -> str:
    """
    Generate Kool-style encouraging feedback.

    level: 'word' | 'phrase' | 'sentence'
    """
    if is_correct:
        if level == 'word':
            return f"Ssss-{target}, YES! Beautiful /s/ sound! 🌟 Ready for the next one?"
        elif level == 'phrase':
            return f"Ssss-{target}, YES! You said it perfectly! 🌟 Ready for the next one?"
        else:
            return f"Ssss-{target}, YES! Amazing sentence! 🌟 Ready for the next one?"
    else:
        # Incorrect - be encouraging
        if recognized:
            # Check if they used an /s/ word variant
            recognized_words = recognized.lower().split()
            s_words_found = [w for w in recognized_words if contains_s_substitution(w)]
            if s_words_found:
                return f"Ooh I heard '{recognized}'! You found an /s/ word! Let's try saying it together: Ssss-{target}... Ready for the next one?"
            return f"Ooh I heard '{recognized}'! Let's try together: Ssss-{target}... Ready for the next one?"
        else:
            return f"I'll give you a hint! Sssss... what starts with the snake sound? Ready for the next one?"


def assess_target(recognized_text: str, target: str, level: str) -> tuple[bool, float, str]:
    """
    Main assessment function for words, phrases, and sentences.

    Returns: (is_correct, confidence, feedback)
    """
    recognized = recognized_text.lower().strip()
    target_lower = target.lower().strip()

    if not recognized:
        return False, 0.0, build_feedback(target, "", False, level)

    target_words = target_lower.split()
    all_present, partial = all_words_present(recognized, target_words)

    if all_present:
        return True, 1.0, build_feedback(target, recognized, True, level)

    if partial >= 0.5:
        # Most words correct - still a win
        return True, 0.7, build_feedback(target, recognized, True, level)

    # Check if wrong but has /s/ word attempts
    recognized_words = recognized.split()
    s_word_attempts = [w for w in recognized_words if contains_s_substitution(w) or w in target_lower]

    if s_word_attempts:
        return False, 0.3, build_feedback(target, recognized, False, level)

    return False, 0.1, build_feedback(target, recognized, False, level)


def assess_sound_isolation(recognized_text: str) -> tuple[bool, float, str]:
    """
    Assess whether the child correctly produced an isolated /s/ sound (Unit 1).

    Whisper may transcribe this as: 'ssss', 'ess', 's', 'sssss', 'shh', etc.
    We look for common /s/ patterns and reject non-/s/ sounds.
    """
    if not recognized_text:
        return False, 0.0, "I'll give you a hint! Sssss... try making the snake sound! Ready for the next one?"

    recognized = recognized_text.lower().strip()

    # Patterns that indicate a correct /s/ production
    # Whisper often transcribes 'ssss' as 'ess', 's', 'ssss', 'sss', etc.
    s_patterns = [
        'ssss', 'sssss', 'ssssss',   # repeated s (common transcription)
        'ess', 'esss', 'essss',        # what 'ssss' often becomes
        ' s ', 's ', ' s',            # single s
        's.s', 's s',                 # s with spaces
        'ssh', 'sshh',                # sometimes whispered s
    ]

    # Anti-patterns: sounds that are definitely NOT /s/
    non_s_patterns = ['th', 'f ', ' sh', 'ch', 't ', 'd ']

    has_s = any(p in recognized for p in s_patterns)
    has_non_s = any(p in recognized for p in non_s_patterns)

    if has_s and not has_non_s:
        return True, 1.0, f"Ssss-{recognized}, YES! Beautiful /s/ sound! 🌟 Ready for the next one?"
    else:
        # Check if it's close (e.g. 'th' which is common mispronunciation)
        if any(p in recognized for p in ['th']):
            return False, 0.3, f"Ooh I heard '{recognized}'! You made a different sound. Let's try together: Sssss... like a snake! Ready for the next one?"
        return False, 0.1, f"Ooh I heard '{recognized}'! Let's try making the snake sound: Sssss... Ready for the next one?"


def assess_syllable_unit2(recognized_text: str, target: str) -> tuple[bool, float, str]:
    """
    Assess a syllable production for Unit 2 (e.g. 'sa', 'see', 'so', 'su', 'si').
    The child should produce the /s/ sound followed by a vowel.
    """
    if not recognized_text:
        return False, 0.0, f"I'll give you a hint! Sssss... let's say the syllable together! Ready for the next one?"

    recognized = recognized_text.lower().strip()

    # Syllable must contain /s/ and the target vowel
    # Common transcriptions: 'sa' -> 'ess', 'sah', 'sa'; 'see' -> 'si', 'see', 'ess'
    # Extract the vowel part from target
    vowel = target[1:] if len(target) > 1 else target  # e.g. 'a', 'ee', 'o'

    # Check if recognized contains an /s/ + vowel pattern
    s_vowel_patterns = [
        f's{vowel}',      # direct: 'sa', 'so'
        f'ess{vowel}',    # whisper often adds 'ess': 'essa', 'esso'
        f'ss{vowel}',     # double s: 'ssa', 'sso'
        f' s{vowel}',     # with leading space
    ]

    has_s_vowel = any(p in recognized for p in s_vowel_patterns)

    # Also check for close match with similarity
    target_sim = word_similarity(recognized, target)
    if target_sim >= 0.6:
        return True, target_sim, f"Ssss-{target}, YES! Beautiful /s/ syllable! 🌟 Ready for the next one?"

    if has_s_vowel:
        return True, 0.8, f"Ssss-{target}, YES! You said the /s/ + vowel perfectly! 🌟 Ready for the next one?"

    # Check for /s/ presence (partial credit)
    s_patterns = ['ssss', 'ess', 'sss', ' s ', 'ssh']
    has_s = any(p in recognized for p in s_patterns)
    if has_s:
        return False, 0.4, f"Ooh I heard '{recognized}'! You're making the /s/ sound! Let's add the vowel: Ssss-{target}... Ready for the next one?"

    return False, 0.1, f"Ooh I heard '{recognized}'! Let's try saying the syllable with /s/: Ssss-{target}... Ready for the next one?"
