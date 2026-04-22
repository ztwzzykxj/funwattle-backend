"""
S Initial Sound Learning Unit Data Seeder
Based on Team ALMOND TASKS requirements

Unit 1: Isolation - Focus on /s/ sound alone
Unit 2: Syllable - /s/ + vowels (sa, see, so, su, si)
Unit 3: Word - Words starting with /s/
Unit 4: Phrase - 2-3 word phrases
Unit 5: Sentence - Full sentences
Unit 6: Conversation - Open practice
"""

LEARNING_UNITS = [
    {
        "title": "Unit 1: Sound Isolation",
        "description": "Learn to produce the /s/ sound in isolation. Master the basic 'snake sound' before combining it with vowels.",
        "category": "articulation",
        "image": "🐍",
        "exercises": [
            {
                "title": "Hear the Snake Sound",
                "description": "Listen carefully to the /s/ sound",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Listen to the snake sound",
                        "type": "audio_model",
                        "target_sound": "s",
                        "expected_answer": "s",
                        "helper_text": "Can you hear the snake? Sssss..."
                    },
                    {
                        "prompt": "Try to make the snake sound",
                        "type": "speech_practice",
                        "target_sound": "s",
                        "expected_answer": "s",
                        "helper_text": "Make your tongue flat and push air through your teeth. Sssss!"
                    },
                ]
            },
            {
                "title": "Hold the Snake Sound",
                "description": "Hold the /s/ sound for 3 seconds",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Hold the snake sound for 3 seconds",
                        "type": "speech_practice",
                        "target_sound": "s",
                        "expected_answer": "sssss",
                        "helper_text": "Keep your tongue flat and blow air. Ssss-ssss-ssss!",
                        "min_duration": 3
                    },
                    {
                        "prompt": "Make the snake sound extra long!",
                        "type": "speech_practice",
                        "target_sound": "s",
                        "expected_answer": "sssssss",
                        "helper_text": "Super long snake! Ssssssssss!",
                        "min_duration": 5
                    },
                ]
            },
            {
                "title": "Quick Snake Bites",
                "description": "Say short, quick /s/ sounds",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Say quick snake sounds",
                        "type": "speech_practice",
                        "target_sound": "s",
                        "expected_answer": "s-s-s",
                        "helper_text": "Short and sharp! s-s-s like a little snake!"
                    },
                    {
                        "prompt": "Three quick snakes!",
                        "type": "speech_practice",
                        "target_sound": "s",
                        "expected_answer": "s s s",
                        "helper_text": "s-s-s-s-s-s! You did it!"
                    },
                ]
            },
        ]
    },
    {
        "title": "Unit 2: Syllables",
        "description": "Combine /s/ with vowels to make syllables. SA - SEE - SO - SU - SI",
        "category": "articulation",
        "image": "🎵",
        "exercises": [
            {
                "title": "Hear the Syllables",
                "description": "Listen to /s/ + vowel combinations",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Listen: SA",
                        "type": "audio_model",
                        "target_sound": "sa",
                        "expected_answer": "sa",
                        "syllable": "sa"
                    },
                    {
                        "prompt": "Listen: SEE",
                        "type": "audio_model",
                        "target_sound": "see",
                        "expected_answer": "see",
                        "syllable": "see"
                    },
                    {
                        "prompt": "Listen: SO",
                        "type": "audio_model",
                        "target_sound": "so",
                        "expected_answer": "so",
                        "syllable": "so"
                    },
                    {
                        "prompt": "Listen: SU",
                        "type": "audio_model",
                        "target_sound": "su",
                        "expected_answer": "su",
                        "syllable": "su"
                    },
                    {
                        "prompt": "Listen: SI",
                        "type": "audio_model",
                        "target_sound": "si",
                        "expected_answer": "si",
                        "syllable": "si"
                    },
                ]
            },
            {
                "title": "Say the Syllables",
                "description": "Repeat the syllables you hear",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Say SA - like a snake saying 'sa'!",
                        "type": "speech_practice",
                        "target_sound": "sa",
                        "expected_answer": "sa",
                        "syllable": "sa"
                    },
                    {
                        "prompt": "Say SEE - like a snake saying 'see'!",
                        "type": "speech_practice",
                        "target_sound": "see",
                        "expected_answer": "see",
                        "syllable": "see"
                    },
                    {
                        "prompt": "Say SO - like a snake saying 'so'!",
                        "type": "speech_practice",
                        "target_sound": "so",
                        "expected_answer": "so",
                        "syllable": "so"
                    },
                    {
                        "prompt": "Say SU - like a snake saying 'su'!",
                        "type": "speech_practice",
                        "target_sound": "su",
                        "expected_answer": "su",
                        "syllable": "su"
                    },
                    {
                        "prompt": "Say SI - like a snake saying 'si'!",
                        "type": "speech_practice",
                        "target_sound": "si",
                        "expected_answer": "si",
                        "syllable": "si"
                    },
                ]
            },
            {
                "title": "Syllable Chains",
                "description": "Say multiple syllables in a row",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Say SA-SA-SA",
                        "type": "speech_practice",
                        "target_sound": "sa",
                        "expected_answer": "sa sa sa",
                        "syllable": "sa"
                    },
                    {
                        "prompt": "Say SEE-SEE-SEE",
                        "type": "speech_practice",
                        "target_sound": "see",
                        "expected_answer": "see see see",
                        "syllable": "see"
                    },
                    {
                        "prompt": "Say SO-SO-SO",
                        "type": "speech_practice",
                        "target_sound": "so",
                        "expected_answer": "so so so",
                        "syllable": "so"
                    },
                ]
            },
        ]
    },
    {
        "title": "Unit 3: Words",
        "description": "Use /s/ at the start of words. Sun, Sea, Sock, Soup, Seed, Safe...",
        "category": "articulation",
        "image": "📝",
        "exercises": [
            {
                "title": "Magic Box Words",
                "description": "Kool's magic box shows you /s/ words",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "What do you see? Ssssun!",
                        "type": "speech_practice",
                        "target_word": "sun",
                        "expected_answer": "sun",
                        "emoji": "☀️",
                        "hint": "It's bright and warm in the sky!"
                    },
                    {
                        "prompt": "What do you see? Ssssea!",
                        "type": "speech_practice",
                        "target_word": "sea",
                        "expected_answer": "sea",
                        "emoji": "🌊",
                        "hint": "You can swim in this blue water!"
                    },
                    {
                        "prompt": "What do you see? Ssssock!",
                        "type": "speech_practice",
                        "target_word": "sock",
                        "expected_answer": "sock",
                        "emoji": "🧦",
                        "hint": "You wear this on your foot!"
                    },
                    {
                        "prompt": "What do you see? Ssssoup!",
                        "type": "speech_practice",
                        "target_word": "soup",
                        "expected_answer": "soup",
                        "emoji": "🍲",
                        "hint": "This is nice and hot to eat!"
                    },
                    {
                        "prompt": "What do you see? Sssseed!",
                        "type": "speech_practice",
                        "target_word": "seed",
                        "expected_answer": "seed",
                        "emoji": "🌱",
                        "hint": "This tiny thing grows into a big tree!"
                    },
                    {
                        "prompt": "What do you see? Ssssafe!",
                        "type": "speech_practice",
                        "target_word": "safe",
                        "expected_answer": "safe",
                        "emoji": "🏠",
                        "hint": "This means nothing can hurt you!"
                    },
                ]
            },
            {
                "title": "Word Challenge",
                "description": "Try saying these /s/ words",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Say: SAND",
                        "type": "speech_practice",
                        "target_word": "sand",
                        "expected_answer": "sand",
                        "emoji": "🏖️",
                        "hint": "You find this at the beach!"
                    },
                    {
                        "prompt": "Say: SOAP",
                        "type": "speech_practice",
                        "target_word": "soap",
                        "expected_answer": "soap",
                        "emoji": "🧼",
                        "hint": "This helps you get clean!"
                    },
                    {
                        "prompt": "Say: SOON",
                        "type": "speech_practice",
                        "target_word": "soon",
                        "expected_answer": "soon",
                        "emoji": "⏰",
                        "hint": "It means 'in a little while'"
                    },
                    {
                        "prompt": "Say: SIDE",
                        "type": "speech_practice",
                        "target_word": "side",
                        "expected_answer": "side",
                        "emoji": "📐",
                        "hint": "The edge of something"
                    },
                ]
            },
        ]
    },
    {
        "title": "Unit 4: Phrases",
        "description": "Put /s/ words into 2-3 word phrases",
        "category": "articulation",
        "image": "📖",
        "exercises": [
            {
                "title": "Two Word Phrases",
                "description": "Say the phrase with Kool",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Say with Kool: SSSSUN... bright!",
                        "type": "speech_practice",
                        "target_phrase": "sun bright",
                        "expected_answer": "sun bright",
                        "phrase_template": "{word} bright"
                    },
                    {
                        "prompt": "Say with Kool: SSSSEA... blue!",
                        "type": "speech_practice",
                        "target_phrase": "sea blue",
                        "expected_answer": "sea blue",
                        "phrase_template": "{word} blue"
                    },
                    {
                        "prompt": "Say with Kool: SSSSOCK... soft!",
                        "type": "speech_practice",
                        "target_phrase": "sock soft",
                        "expected_answer": "sock soft",
                        "phrase_template": "{word} soft"
                    },
                    {
                        "prompt": "Say with Kool: SSSSOUP... yummy!",
                        "type": "speech_practice",
                        "target_phrase": "soup yummy",
                        "expected_answer": "soup yummy",
                        "phrase_template": "{word} yummy"
                    },
                ]
            },
            {
                "title": "Action Phrases",
                "description": "Add action words to /s/ words",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Say: SAND... I see sand!",
                        "type": "speech_practice",
                        "target_phrase": "i see sand",
                        "expected_answer": "i see sand",
                        "phrase_template": "I see {word}!"
                    },
                    {
                        "prompt": "Say: SOUP... I want soup!",
                        "type": "speech_practice",
                        "target_phrase": "i want soup",
                        "expected_answer": "i want soup",
                        "phrase_template": "I want {word}!"
                    },
                    {
                        "prompt": "Say: SOCKS... I have socks!",
                        "type": "speech_practice",
                        "target_phrase": "i have socks",
                        "expected_answer": "i have socks",
                        "phrase_template": "I have {word}s!"
                    },
                ]
            },
        ]
    },
    {
        "title": "Unit 5: Sentences",
        "description": "Use /s/ words in full sentences",
        "category": "articulation",
        "image": "💬",
        "exercises": [
            {
                "title": "Say a Full Sentence",
                "description": "Make a complete sentence with /s/ words",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Say: I see the SUN in the sky",
                        "type": "speech_practice",
                        "target_sentence": "i see the sun in the sky",
                        "expected_answer": "i see the sun in the sky",
                        "keywords": ["sun", "sky"]
                    },
                    {
                        "prompt": "Say: I like to play in the SAND",
                        "type": "speech_practice",
                        "target_sentence": "i like to play in the sand",
                        "expected_answer": "i like to play in the sand",
                        "keywords": ["sand", "play"]
                    },
                    {
                        "prompt": "Say: The SOUP is hot",
                        "type": "speech_practice",
                        "target_sentence": "the soup is hot",
                        "expected_answer": "the soup is hot",
                        "keywords": ["soup", "hot"]
                    },
                    {
                        "prompt": "Say: I wear SOCKS on my feet",
                        "type": "speech_practice",
                        "target_sentence": "i wear socks on my feet",
                        "expected_answer": "i wear socks on my feet",
                        "keywords": ["socks", "feet"]
                    },
                ]
            },
            {
                "title": "Sentence Builder",
                "description": "Build longer sentences",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Say: THE SUN IS BIG AND BRIGHT",
                        "type": "speech_practice",
                        "target_sentence": "the sun is big and bright",
                        "expected_answer": "the sun is big and bright",
                        "keywords": ["sun", "big", "bright"]
                    },
                    {
                        "prompt": "Say: I SWIM IN THE SEA",
                        "type": "speech_practice",
                        "target_sentence": "i swim in the sea",
                        "expected_answer": "i swim in the sea",
                        "keywords": ["swim", "sea"]
                    },
                ]
            },
        ]
    },
    {
        "title": "Unit 6: Conversation",
        "description": "Use your /s/ sounds in natural conversation with Kool",
        "category": "articulation",
        "image": "🗣️",
        "exercises": [
            {
                "title": "Chat with Kool",
                "description": "Have a conversation about /s/ words",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Kool asks: What is your favourite /s/ word?",
                        "type": "conversation",
                        "expected_contains": ["sun", "sea", "sock", "soup", "sand", "seed", "safe", "soap"],
                        "follow_up": "That's awesome! Tell me more about it!"
                    },
                    {
                        "prompt": "Kool asks: Can you tell me something about the SUN?",
                        "type": "conversation",
                        "expected_contains": ["sun"],
                        "follow_up": "Great! The sun is ssso bright!"
                    },
                    {
                        "prompt": "Kool asks: What do you like to do at the SEA?",
                        "type": "conversation",
                        "expected_contains": ["sea", "swim", "sand"],
                        "follow_up": "That sounds like sssuch fun!"
                    },
                ]
            },
            {
                "title": "Story Time",
                "description": "Make up a story using /s/ sounds",
                "exercise_type": "speaking",
                "questions": [
                    {
                        "prompt": "Kool says: Tell me a short story about a SUN and a SEA",
                        "type": "conversation",
                        "expected_contains": ["sun", "sea"],
                        "follow_up": "What a ssspetacular ssstory!"
                    },
                    {
                        "prompt": "Kool says: Tell me about something you SEEE every day that has /s/",
                        "type": "conversation",
                        "expected_contains": ["sun", "sock", "soup", "soap", "side"],
                        "follow_up": "Wonderful! You found ssso many /s/ words!"
                    },
                ]
            },
        ]
    },
]


def get_all_content():
    """Return all learning content for seeding"""
    return LEARNING_UNITS
