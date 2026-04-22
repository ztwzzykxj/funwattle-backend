
@api_view(['POST'])
@permission_classes([AllowAny])
def guess_the_word(request):
    """
    Guess the Word game - LLM gives a vague description, user guesses via speech.
    
    Accepts JSON body: 
    {
        "targetWord": "sun",
        "targetEmoji": "☀️",
        "action": "get_hint" | "evaluate",
        "userGuess": "the sun" (for evaluate action),
        "conversationHistory": [] (optional, for context)
    }
    
    Returns: 
    - For get_hint: { "hint": "...", "llmSpeech": "..." }
    - For evaluate: { "isCorrect": bool, "feedback": "...", "llmSpeech": "..." }
    """
    target_word = request.data.get('targetWord', '').strip().lower()
    target_emoji = request.data.get('targetEmoji', '')
    action = request.data.get('action', 'get_hint')
    user_guess = request.data.get('userGuess', '').strip()
    conversation_history = request.data.get('conversationHistory', [])
    
    if not target_word:
        return Response(
            {'error': 'No target word provided'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Build conversation context for LLM
    history_text = ""
    if conversation_history:
        history_text = "\n".join([
            f"Child guessed: {h.get('guess', '')} - You said: {h.get('feedback', '')}"
            for h in conversation_history[-3:]  # Last 3 exchanges
        ])
    
    if action == 'get_hint':
        # Generate initial hint
        hint_prompt = f"""You are giving a hint for a guessing game. The target word is "{target_word}" (emoji: {target_emoji}).

Generate ONE short, vague hint that helps a child guess the word WITHOUT saying the word directly.
The hint should describe a characteristic or clue.
Examples for "sun": "This is something bright in the sky"
Examples for "sock": "You wear this on your foot"
Examples for "star": "This twinkles at night"

Keep it to ONE short sentence only. Be playful and child-friendly."""
        
        if _use_hf and HF_CLIENT:
            try:
                response = HF_CLIENT.chat_completion(
                    model=HF_LLM_MODEL,
                    messages=[{"role": "user", "content": hint_prompt}],
                    max_tokens=80,
                    temperature=0.9,
                )
                hint = response.choices[0].message.content.strip()
            except Exception as e:
                print(f"[LLM hint error] {e}")
                hint = _get_fallback_hint(target_word)
        else:
            hint = _get_fallback_hint(target_word)
        
        return Response({
            'hint': hint,
            'targetWord': target_word,
            'targetEmoji': target_emoji,
        })
    
    elif action == 'evaluate':
        if not user_guess:
            return Response(
                {'error': 'No user guess provided'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if the guess contains the target keyword
        guess_lower = user_guess.lower()
        is_correct = target_word.lower() in guess_lower
        
        # Generate feedback using LLM
        evaluation_prompt = f"""You are playing a guessing game with a child.

Target word: "{target_word}" (emoji: {target_emoji})
Child's guess: "{user_guess}"

Previous conversation:
{history_text if history_text else "No previous guesses."}

Rules:
- NEVER say the target word directly until the child gets it right
- If CORRECT: Celebrate enthusiastically with the word spelled out: "Ssss-{target_word.upper()}, YES!"
- If WRONG: Give a gentle, encouraging hint WITHOUT saying the answer
- Keep responses to 1-2 short sentences
- Be warm and encouraging like Kool the Koala

Generate only your response as if speaking to the child."""
        
        if _use_hf and HF_CLIENT:
            try:
                response = HF_CLIENT.chat_completion(
                    model=HF_LLM_MODEL,
                    messages=[{"role": "user", "content": evaluation_prompt}],
                    max_tokens=100,
                    temperature=0.8,
                )
                feedback = response.choices[0].message.content.strip()
            except Exception as e:
                print(f"[LLM feedback error] {e}")
                feedback = _get_fallback_feedback(target_word, user_guess, is_correct)
        else:
            feedback = _get_fallback_feedback(target_word, user_guess, is_correct)
        
        return Response({
            'isCorrect': is_correct,
            'feedback': feedback,
            'targetWord': target_word,
            'targetEmoji': target_emoji,
        })
    
    else:
        return Response(
            {'error': f'Unknown action: {action}'},
            status=status.HTTP_400_BAD_REQUEST
        )


def _get_fallback_hint(target_word: str) -> str:
    """Fallback hints when LLM is not available."""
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
    return hints.get(target_word.lower(), f'This starts with the /s/ sound!')


def _get_fallback_feedback(target_word: str, user_guess: str, is_correct: bool) -> str:
    """Fallback feedback when LLM is not available."""
    if is_correct:
        return f"Ssss-{target_word.upper()}, YES! Amazing! You got it! 🎉"
    else:
        return f"Hmm, you guessed {user_guess}! That's not quite it. Try thinking about something that {_get_fallback_hint(target_word).lower()} Keep trying! 💪"
