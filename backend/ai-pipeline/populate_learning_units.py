"""
populate_learning_units.py - Populates database with ALL 6 Units of /s/ sound content.
Each unit: 5 sessions, ~40-50 productions per session.
"""
import os, sys, django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()
from controller.models import Learning_Unit, Exercise, Question

def clear_all():
    Question.objects.all().delete()
    Exercise.objects.all().delete()
    Learning_Unit.objects.all().delete()

def make_q(ex, qtype, pdata, order):
    Question.objects.create(exercise=ex, question_type=qtype, question_data=pdata, order=order)

def make_ex(unit, title, desc, etype, order, questions):
    ex, created = Exercise.objects.get_or_create(learning_unit=unit, title=title, defaults={"description": desc, "exercise_type": etype, "order": order})
    if created:
        for i, (qt, pd) in enumerate(questions):
            make_q(ex, qt, pd, i+1)
    return ex

# ============================================================
# UNIT 1: Sound Isolation
# ============================================================
print("=== Creating Unit 1: Sound Isolation ===")
u1, _ = Learning_Unit.objects.get_or_create(title="Unit 1: Sound Isolation", defaults={"description": "Learn the /s/ sound in isolation - the snake sound!", "image": "https://images.unsplash.com/photo-1531384441138-273af326d6d2?w=400", "category": "articulation"})

# Session 1
make_ex(u1, "S1: Sound Detective", "Hear two sounds, tap the snake", "multiple_select", 1, [
    ("audio_choice", {"prompt": "Which is the snake?", "options": ["Ssssss", "Mmmmm"], "correct": 0}),
    ("audio_choice", {"prompt": "Which is the snake?", "options": ["Ssssss", "Shhhhh"], "correct": 0}),
    ("audio_choice", {"prompt": "Which is the snake?", "options": ["Ssssss", "Ffffff"], "correct": 0}),
    ("audio_choice", {"prompt": "Which is the snake?", "options": ["Ssssss", "Tttttt"], "correct": 0}),
])
make_ex(u1, "S1: Make the Sound", "Make the snake sound", "speaking", 2, [
    ("speaking", {"prompt": "Make the snake sound!", "target": "Ssssss", "phoneme": "s", "position": "isolation"}),
    ("speaking", {"prompt": "Make it again!", "target": "Ssssss", "phoneme": "s", "position": "isolation"}),
])
make_ex(u1, "S1: Hold the Sound", "Hold the snake sound", "speaking", 3, [
    ("speaking", {"prompt": "Hold for 2 seconds!", "target": "Sss", "phoneme": "s", "duration": 2}),
    ("speaking", {"prompt": "Hold for 3 seconds!", "target": "Ssss", "phoneme": "s", "duration": 3}),
    ("speaking", {"prompt": "Hold for 4 seconds!", "target": "Sssss", "phoneme": "s", "duration": 4}),
])
make_ex(u1, "S1: Sound Copy", "Listen and copy", "speaking", 4, [
    ("echo", {"prompt": "Copy: Ssss", "target": "Sssss", "phoneme": "s"}),
    ("echo", {"prompt": "Copy: Ssssss", "target": "Ssssss", "phoneme": "s"}),
])
make_ex(u1, "S1: Sound Control", "Short vs long sounds", "speaking", 5, [
    ("speaking", {"prompt": "Short 'ss' like a little snake", "target": "Ss", "variation": "short"}),
    ("speaking", {"prompt": "Long 'ssssss' like a big snake", "target": "Sssssss", "variation": "long"}),
])

# Session 2
make_ex(u1, "S2: Sound Detective", "More sound listening", "multiple_select", 1, [
    ("audio_choice", {"prompt": "Which is the snake?", "options": ["Ssssss", "Nnnnnn"], "correct": 0}),
    ("audio_choice", {"prompt": "Which is the snake?", "options": ["Ssssss", "Llllll"], "correct": 0}),
    ("audio_choice", {"prompt": "Which is the snake?", "options": ["Ssssss", "Rrrrrr"], "correct": 0}),
])
make_ex(u1, "S2: Make Sounds", "Practice making sounds", "speaking", 2, [
    ("speaking", {"prompt": "Make the snake sound!", "target": "Ssssss", "phoneme": "s"}),
    ("speaking", {"prompt": "Make it long!", "target": "Ssssssss", "phoneme": "s"}),
])
make_ex(u1, "S2: Hold Longer", "Build stamina", "speaking", 3, [
    ("speaking", {"prompt": "Hold for 3 seconds!", "target": "Ssss", "duration": 3}),
    ("speaking", {"prompt": "Hold for 5 seconds!", "target": "Ssssss", "duration": 5}),
])
make_ex(u1, "S2: Copy Length", "Match the length", "speaking", 4, [
    ("echo", {"prompt": "Copy this sound", "target": "Sss"}),
    ("echo", {"prompt": "Copy this sound", "target": "Sssssss"}),
])
make_ex(u1, "S2: Short vs Long", "Practice control", "speaking", 5, [
    ("speaking", {"prompt": "Short sound!", "target": "Ss", "variation": "short"}),
    ("speaking", {"prompt": "Long sound!", "target": "Sssssss", "variation": "long"}),
])

# Session 3
make_ex(u1, "S3: Super Detective", "Find the snake sound", "multiple_select", 1, [
    ("audio_choice", {"prompt": "Tap the snake!", "options": ["Ssssss", "Kkkkkk"], "correct": 0}),
    ("audio_choice", {"prompt": "Tap the snake!", "options": ["Hhhhhh", "Ssssss"], "correct": 1}),
    ("audio_choice", {"prompt": "Tap the snake!", "options": ["Ssssss", "Wwwwww"], "correct": 0}),
])
make_ex(u1, "S3: Super Maker", "Make great sounds", "speaking", 2, [
    ("speaking", {"prompt": "Make your best snake!", "target": "Ssssss", "phoneme": "s"}),
])
make_ex(u1, "S3: Hold Steady", "Hold it steady", "speaking", 3, [
    ("speaking", {"prompt": "Hold 4 seconds steady!", "target": "Sssss", "duration": 4}),
    ("speaking", {"prompt": "Hold 5 seconds steady!", "target": "Ssssss", "duration": 5}),
])
make_ex(u1, "S3: Echo Expert", "Be an echo expert", "speaking", 4, [
    ("echo", {"prompt": "Perfect echo!", "target": "Sssssss"}),
])
make_ex(u1, "S3: Control Challenge", "Control your sounds", "speaking", 5, [
    ("speaking", {"prompt": "Quick short!", "target": "Ss", "variation": "short"}),
    ("speaking", {"prompt": "Slow long!", "target": "Sssssss", "variation": "long"}),
])

# Session 4
make_ex(u1, "S4: Star Detective", "Find the snake sound", "multiple_select", 1, [
    ("audio_choice", {"prompt": "Find the snake!", "options": ["Ssssss", "Chchch"], "correct": 0}),
    ("audio_choice", {"prompt": "Find the snake!", "options": ["Shhhhh", "Ssssss"], "correct": 1}),
    ("audio_choice", {"prompt": "Find the snake!", "options": ["Ssssss", "Ththth"], "correct": 0}),
])
make_ex(u1, "S4: Star Maker", "Star-quality sounds", "speaking", 2, [
    ("speaking", {"prompt": "Make a star sound!", "target": "Ssssss", "phoneme": "s"}),
])
make_ex(u1, "S4: Star Hold", "Hold like a star", "speaking", 3, [
    ("speaking", {"prompt": "Hold 5 seconds like a star!", "target": "Ssssss", "duration": 5}),
])
make_ex(u1, "S4: Star Echo", "Perfect echoes", "speaking", 4, [
    ("echo", {"prompt": "Perfect echo!", "target": "Sssssss"}),
])
make_ex(u1, "S4: Star Control", "Perfect control", "speaking", 5, [
    ("speaking", {"prompt": "Perfect short!", "target": "Ss", "variation": "short"}),
    ("speaking", {"prompt": "Perfect long!", "target": "Sssssss", "variation": "long"}),
])

# Session 5
make_ex(u1, "S5: Champion Detective", "You're a champion!", "multiple_select", 1, [
    ("audio_choice", {"prompt": "Which is the snake?", "options": ["Ssssss", "Ffffff"], "correct": 0}),
    ("audio_choice", {"prompt": "Which is the snake?", "options": ["Mmmmm", "Ssssss"], "correct": 1}),
])
make_ex(u1, "S5: Champion Maker", "Champion sounds", "speaking", 2, [
    ("speaking", {"prompt": "Make your champion sound!", "target": "Ssssss", "phoneme": "s"}),
])
make_ex(u1, "S5: Champion Hold", "Hold like a champion", "speaking", 3, [
    ("speaking", {"prompt": "Hold for 6 seconds!", "target": "Sssssss", "duration": 6}),
])
make_ex(u1, "S5: Champion Echo", "Perfect echoes", "speaking", 4, [
    ("echo", {"prompt": "Champion echo!", "target": "Ssssssss"}),
])
make_ex(u1, "S5: Ultimate Control", "Ultimate control", "speaking", 5, [
    ("speaking", {"prompt": "Short and crisp!", "target": "Ss", "variation": "short"}),
    ("speaking", {"prompt": "Long and smooth!", "target": "Ssssssss", "variation": "long"}),
])

# ============================================================
# UNIT 2: Syllables
# ============================================================
print("=== Creating Unit 2: Syllables ===")
u2, _ = Learning_Unit.objects.get_or_create(title="Unit 2: Syllables", defaults={"description": "Combine /s/ with vowels: sa, see, so, su, si", "image": "https://images.unsplash.com/photo-1502685104226-ee32379fefbe?w=400", "category": "articulation"})

syllable_data = [
    ("S1", ["sa", "see"], [("sa", "ta"), ("see", "tee")]),
    ("S2", ["so", "su"], [("so", "go"), ("su", "moo")]),
    ("S3", ["sa", "see", "so", "su", "si"], [("sa", "ta"), ("see", "tee"), ("so", "go")]),
    ("S4", ["sa-sa", "see-see", "so-so"], [("sa-sa", "ta-ta"), ("see-see", "tee-tee")]),
    ("S5", ["si-si-si", "su-su-su"], [("si-si-si", "ti-ti-ti")]),
]

for sidx, (sname, syls, distractors) in enumerate(syllable_data, 1):
    make_ex(u2, f"U2 {sname}: Listen", "Hold to hear syllable", "multiple_select", 1, [(dist[0], {"prompt": "Which starts with /s/?", "options": [dist[0], dist[1]], "correct": 0}) for dist in distractors])
    make_ex(u2, f"U2 {sname}: Say", "Repeat the syllable", "speaking", 2, [(s, {"prompt": f"Say: {s}", "target": s, "position": "syllable"}) for s in syls for _ in range(3)])
    make_ex(u2, f"U2 {sname}: Rhythm", "Say with rhythm", "speaking", 3, [(c, {"prompt": f"Say with rhythm: {c}", "target": c}) for c in [f"{s}-{s}" for s in syls[:2]]])
    make_ex(u2, f"U2 {sname}: Chains", "Syllable chains", "speaking", 4, [(f"{s}-{s}-{s}", {"prompt": f"Say: {s}-{s}-{s}", "target": f"{s}-{s}-{s}"}) for s in syls[:1]])

# ============================================================
# UNIT 3: Words
# ============================================================
print("=== Creating Unit 3: Words ===")
u3, _ = Learning_Unit.objects.get_or_create(title="Unit 3: Words", defaults={"description": "Produce /s/ in CVC words: sun, sock, soup, and more!", "image": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=400", "category": "articulation"})

word_data = [
    (["sun", "sip", "sock", "sand", "soap"], [("sun", "bun"), ("sip", "lip"), ("sock", "rock"), ("sand", "band")]),
    (["seal", "seed", "star", "sit", "sail"], [("star", "car"), ("sit", "bit"), ("seal", "wheel"), ("seed", "bead")]),
    (["snake", "snow", "sun", "sock", "sand"], [("snake", "cake"), ("snow", "bow"), ("sun", "bun"), ("soap", "rope")]),
    (["snow", "sand", "sun", "seed", "sock"], [("snow", "bow"), ("sand", "hand"), ("sun", "run"), ("sock", "rock")]),
    (["sun", "star", "sock", "sand", "soap"], [("sun", "bun"), ("star", "car"), ("sock", "rock"), ("sand", "band")]),
]

for sidx, (words, distractors) in enumerate(word_data, 1):
    make_ex(u3, f"U3 S{sidx}: Detective", "Tap the /s/ word", "multiple_select", 1, [(d[0], {"prompt": "Which starts with /s/?", "options": [d[0], d[1]], "correct": 0, "target": d[0]}) for d in distractors])
    make_ex(u3, f"U3 S{sidx}: Say Word", "Say the word", "speaking", 2, [(w, {"prompt": f"Say: {w}", "target": w, "position": "initial"}) for w in words[:4] for _ in range(3)])
    make_ex(u3, f"U3 S{sidx}: Picture", "Name the picture", "multiple_drag", 3, [(f"big {w}", {"prompt": f"Drag to: big {w}", "target": w, "phrase": f"big {w}"}) for w in words[:3]])
    make_ex(u3, f"U3 S{sidx}: Sort", "Sort the words", "ordered_drag", 4, [("ball", {"prompt": "Drag 'ball' to basket", "target": "ball", "starts_with_s": False}), ("cat", {"prompt": "Drag 'cat' to basket", "target": "cat", "starts_with_s": False})] + [(w, {"prompt": f"Drag '{w}' to /s/ basket", "target": w, "starts_with_s": True}) for w in words[:2]])
    make_ex(u3, f"U3 S{sidx}: Complete", "Fill in the blank", "multiple_select", 5, [("ball", {"prompt": f"I see a ___", "options": [words[0], "ball", "cat"], "correct": 0}), ("ball", {"prompt": f"I want some ___", "options": [words[1], "ball", "cat"], "correct": 0})])

# ============================================================
# UNIT 4: Phrases
# ============================================================
print("=== Creating Unit 4: Phrases ===")
u4, _ = Learning_Unit.objects.get_or_create(title="Unit 4: Phrases", defaults={"description": "Produce /s/ in phrases: big sun, red sock, hot soup!", "image": "https://images.unsplash.com/photo-1508739773434-c26b3d09e071?w=400", "category": "articulation"})

phrase_data = [
    (["big sun", "red sock", "hot soup", "soft sand", "small star", "sweet sip"], [("big sun", "big bun"), ("red sock", "red rock"), ("hot soup", "hot loop")]),
    (["sit here", "sail boat", "sun is hot", "seal swims", "soup is warm", "sand is soft"], [("sit here", "bit here"), ("sail boat", "mail boat"), ("sun is hot", "bun is hot")]),
    (["big sun", "red sock", "hot soup", "soft sand", "small star", "sweet sip"], [("soft sand", "soft band"), ("small star", "small car"), ("sweet sip", "sweet lip")]),
    (["small snake", "soft seat", "soap is clean", "seal is fast", "soup is warm", "sand is hot"], [("small snake", "small cake"), ("soft seat", "soft heat"), ("soap is clean", "soap is lean")]),
    (["soft snow", "small star", "sunny sky", "sit down", "sandy beach", "sun is bright"], [("soft snow", "soft bow"), ("sunny sky", "bunny sky"), ("sandy beach", "bandy beach")]),
]

for sidx, (phrases, distractors) in enumerate(phrase_data, 1):
    make_ex(u4, f"U4 S{sidx}: Listen", "Listen and tap", "multiple_select", 1, [(d[0], {"prompt": "Which has /s/?", "options": [d[0], d[1]], "correct": 0}) for d in distractors])
    make_ex(u4, f"U4 S{sidx}: Say Phrase", "Say the phrase", "speaking", 2, [(p, {"prompt": f"Say: {p}", "target": p, "position": "phrase"}) for p in phrases[:4] for _ in range(3)])
    make_ex(u4, f"U4 S{sidx}: Build", "Build the phrase", "ordered_drag", 3, [(p, {"prompt": f"Build: {p}", "words": p.split(), "target": p}) for p in phrases[:3]])
    make_ex(u4, f"U4 S{sidx}: Complete", "Complete the sentence", "multiple_select", 4, [("ball", {"prompt": f"I see a ___", "options": [phrases[0].split()[-1], "ball", "cat"], "correct": 0}), ("ball", {"prompt": f"The ___ is hot", "options": [phrases[2].split()[-1], "ball", "cat"], "correct": 0})])
    make_ex(u4, f"U4 S{sidx}: Repeat", "Repeat after Kool", "speaking", 5, [(p, {"prompt": f"Listen and repeat: {p}", "target": p, "position": "phrase"}) for p in phrases[:3]])

# ============================================================
# UNIT 5: Sentences
# ============================================================
print("=== Creating Unit 5: Sentences ===")
u5, _ = Learning_Unit.objects.get_or_create(title="Unit 5: Sentences", defaults={"description": "Produce /s/ in sentences: I see a sun, This is a star!", "image": "https://images.unsplash.com/photo-1456324463128-7ff6903988d8?w=400", "category": "articulation"})

sentence_data = [
    (["I see a sun", "This is a star", "I see a snake", "This is my sock"], [("I see a ___", "sun"), ("This is a ___", "star"), ("I see a ___", "snake"), ("This is my ___", "sock")]),
    (["I sit on the seat", "I wash with soap", "The sun is bright", "I like my soup"], [("I sit on the ___", "seat"), ("I wash with ___", "soap"), ("The ___ is bright", "sun"), ("I like my ___", "soup")]),
    (["I see the snow", "The sand is soft", "I have a sock", "The seal swims"], [("I see the ___", "snow"), ("The ___ is soft", "sand"), ("I have a ___", "sock"), ("The ___ swims", "seal")]),
    (["The sun is shining", "I see a small star", "The snake is long", "I sit on the sand"], [("The ___ is shining", "sun"), ("I see a small ___", "star"), ("The ___ is long", "snake"), ("I sit on the ___", "sand")]),
    (["The star is shining", "I see the snow", "This is my sun", "I like to sit"], [("The star is ___", "shining"), ("I see the ___", "snow"), ("This is my ___", "sun"), ("I like to ___", "sit")]),
]

for sidx, (sentences, completions) in enumerate(sentence_data, 1):
    make_ex(u5, f"U5 S{sidx}: Complete", "Fill in the blank", "multiple_select", 1, [("ball", {"prompt": c[0], "options": [c[1], "ball", "cat"], "correct": 0}) for c in completions])
    make_ex(u5, f"U5 S{sidx}: Say Sentence", "Say the sentence", "speaking", 2, [(s, {"prompt": f"Say: {s}", "target": s, "position": "sentence"}) for s in sentences[:3]])
    make_ex(u5, f"U5 S{sidx}: Builder", "Build the sentence", "ordered_drag", 3, [(s, {"prompt": f"Build: {s}", "words": s.split(), "target": s}) for s in sentences[:2]])

# ============================================================
# UNIT 6: Early Conversation
# ============================================================
print("=== Creating Unit 6: Early Conversation ===")
u6, _ = Learning_Unit.objects.get_or_create(title="Unit 6: Early Conversation", defaults={"description": "Use /s/ words in conversation!", "image": "https://images.unsplash.com/photo-1516627145497-ae6968895b74?w=400", "category": "articulation"})

conv_data = [
    (["Hello!", "My name is Sam.", "I am seven.", "I like the sun."], ["Hello!", "Nice to meet you!", "That's great!"]),
    (["I have a sock.", "This is my sun.", "I see a star.", "My soap is here."], ["Oh cool!", "Tell me more!", "That's nice!"]),
    (["I sit down.", "I sip my drink.", "I see the sand.", "I swim in the sea."], ["Wow!", "Nice!", "Good job!"]),
    (["I am happy.", "The sun is so bright.", "I feel safe.", "This is so sweet."], ["I'm happy for you!", "That's wonderful!", "Great!"]),
    (["The snake says sssss.", "The seal swims fast.", "The star is shining.", "The snow is soft."], ["What a story!", "Tell me more!", "You're so good at this!"]),
]

for sidx, (phrases, responses) in enumerate(conv_data, 1):
    make_ex(u6, f"U6 S{sidx}: Listen", "Listen and respond", "speaking", 1, [(p, {"prompt": f"Listen: {p}", "target": p, "position": "conversation"}) for p in phrases[:3]])
    make_ex(u6, f"U6 S{sidx}: Role Play", "Practice sentences", "speaking", 2, [(p, {"prompt": f"Say: {p}", "target": p, "position": "conversation"}) for p in phrases[:2]])

print("\n=== ALL UNITS CREATED ===")
print(f"Learning Units: {Learning_Unit.objects.count()}")
print(f"Exercises: {Exercise.objects.count()}")
print(f"Questions: {Question.objects.count()}")
print("\nDone!")
