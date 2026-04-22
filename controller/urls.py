from django.urls import path
from .views import userViews, profileViews, contentViews, assignmentViews, resultViews, azureAIViews, chatViews, gamifyViews, reportViews, notificationViews, unit1Views, unit2Views, unit3Views, unit4Views, unit5Views, unit6Views
from django.http import JsonResponse

urlpatterns = [
    path('', lambda request: JsonResponse({'message': 'API is running'})),
    # User Management
    path('user/create/', userViews.create_user, name='create_user'),
    path('user/<uuid:user_id>/', userViews.get_user, name='get_user'),
    path('user/subscribe/', userViews.subscribe_user, name='subscribe_user'),
    
    # Profile Management
    path('profile/create/', profileViews.create_profile, name='create_profile'),
    path('profile/<uuid:user_id>/list/', profileViews.list_profiles, name='list_profiles'),
    path('profile/<uuid:profile_id>/data/', profileViews.get_profile, name='get_profile'),
    path('profile/<uuid:profile_id>/coins/', profileViews.get_coins, name='get_coins'),
    path('profile/<uuid:profile_id>/coins/', profileViews.update_coins, name='update_coins'),
    path('profile/<uuid:profile_id>/verify-pin/', profileViews.verify_pin, name='verify_pin'),
    
    # Learning Content
    path('content/learning_units/', contentViews.list_learning_units, name='list_learning_units'),
    path('content/<uuid:unit_id>/', contentViews.get_learning_unit, name='get_learning_unit'),
    path('content/<uuid:unit_id>/exercises/', contentViews.list_exercises, name='list_exercises'),
    path('content/exercise/<uuid:exercise_id>/', contentViews.get_exercise, name='get_exercise'),
    path('content/exercise/<uuid:exercise_id>/questions/', contentViews.list_questions, name='list_questions'),
    path('content/question/<uuid:question_id>/', contentViews.get_question, name='get_question'),
    
    # Assignments
    path('assignment/create/', assignmentViews.create_assignment, name='create_assignment'),
    path('assignment/<uuid:child_id>/assigned_to/', assignmentViews.list_assignments, name='list_assignments'),
    path('assignment/<uuid:child_id>/unassign/<uuid:learning_unit_id>/', assignmentViews.unassign_learning_unit, name='unassign_learning_unit'),
    path('assignment/<uuid:assignment_id>/complete/', assignmentViews.complete_assignment, name='complete_assignment'),
    
    # Results & Progress
    path('result/<uuid:child_id>/exercise/<uuid:exercise_id>/', resultViews.submit_exercise_result, name='submit_exercise_result'),
    path('result/<uuid:child_id>/question/<uuid:question_id>/', resultViews.submit_question_result, name='submit_question_result'),
    path('result/<uuid:child_id>/all/', resultViews.get_all_results, name='get_all_results'),
    path('result/<uuid:child_id>/progress/', reportViews.get_progress, name='get_progress'),
    path('result/<uuid:child_id>/report/', reportViews.get_report, name='get_report'),
    
    # AI Services
    path('AI/assess_speech/', azureAIViews.assess_speech, name='assess_speech'),
    path('AI/text_to_speech/', azureAIViews.text_to_speech, name='text_to_speech'),
    path('AI/guess_the_word/', azureAIViews.guess_the_word, name='guess_the_word'),
    path('AI/learning_units/', azureAIViews.list_learning_units_with_progress, name='list_learning_units_with_progress'),
    
    # Gamification
    path('profile/shop/', gamifyViews.list_shop_items, name='list_shop_items'),
    path('profile/<uuid:profile_id>/inv/<uuid:item_id>/', gamifyViews.purchase_item, name='purchase_item'),
    path('profile/<uuid:profile_id>/inventory/', gamifyViews.list_inventory, name='list_inventory'),
    path('profile/<uuid:profile_id>/equip/<uuid:item_id>/', gamifyViews.equip_item, name='equip_item'),
    path('profile/<uuid:profile_id>/unequip/<uuid:item_id>/', gamifyViews.unequip_item, name='unequip_item'),
    
    # Chat
    path('chat/<uuid:profile_id>/rooms/', chatViews.list_chat_rooms, name='list_chat_rooms'),
    path('chat/rooms/create/', chatViews.create_chat_room, name='create_chat_room'),
    path('chat/<uuid:chat_room_id>/messages/', chatViews.list_messages, name='list_messages'),
    path('chat/<uuid:chat_room_id>/messages/', chatViews.send_message, name='send_message'),

    # Notifications
    path('notification/<uuid:profile_id>/', notificationViews.list_notifications, name='list_notifications'),
    path('notification/<uuid:profile_id>/unread_count/', notificationViews.unread_count, name='unread_count'),
    path('notification/<uuid:profile_id>/mark_all_read/', notificationViews.mark_all_read, name='mark_all_read'),
    path('notification/<uuid:notification_id>/read/', notificationViews.mark_as_read, name='mark_as_read'),
    path('notification/create/', notificationViews.create_notification, name='create_notification'),
    path('notification/<uuid:notification_id>/', notificationViews.delete_notification, name='delete_notification'),

    # Unit 1 Speech Therapy
    path('unit1/progress/<uuid:profile_id>/', unit1Views.unit1_progress, name='unit1-progress'),
    path('unit1/submit-production/', unit1Views.submit_sound_production, name='submit-sound-production'),
    path('unit1/assess-sound/', unit1Views.assess_sound, name='assess-sound'),

    # Unit 2 Speech Therapy (Syllables)
    path('unit2/progress/<uuid:profile_id>/', unit2Views.unit2_progress, name='unit2-progress'),
    path('unit2/submit-syllable/', unit2Views.submit_syllable, name='submit-syllable'),
    path('unit2/assess-syllable/', unit2Views.assess_syllable, name='assess-syllable'),
    path('unit2/submit-rhythm/', unit2Views.submit_rhythm_attempt, name='submit-rhythm'),
    path('unit2/syllable-targets/<uuid:profile_id>/', unit2Views.get_syllable_targets, name='syllable-targets'),

    # Unit 3 Speech Therapy (Words)
    path('unit3/progress/<uuid:profile_id>/', unit3Views.unit3_progress, name='unit3-progress'),
    path('unit3/submit-word/', unit3Views.submit_word, name='submit-word'),
    path('unit3/submit-chain/', unit3Views.submit_word_chain, name='submit-chain'),
    path('unit3/word-targets/<uuid:profile_id>/', unit3Views.get_word_targets, name='word-targets'),
    path('unit3/assess-word/', unit3Views.assess_word, name='assess-word'),

    # Unit 4 Speech Therapy (Phrases)
    path('unit4/progress/<uuid:profile_id>/', unit4Views.unit4_progress, name='unit4-progress'),
    path('unit4/submit-phrase/', unit4Views.submit_phrase, name='submit-phrase'),
    path('unit4/assess-phrase/', unit4Views.assess_phrase, name='assess-phrase'),
    path('unit4/submit-match/', unit4Views.submit_phrase_match, name='submit-match'),
    path('unit4/submit-build/', unit4Views.submit_phrase_build, name='submit-build'),
    path('unit4/phrase-targets/<uuid:profile_id>/', unit4Views.get_phrase_targets, name='phrase-targets'),

    # Unit 5 Speech Therapy (Sentences)
    path('unit5/progress/<uuid:profile_id>/', unit5Views.unit5_progress, name='unit5-progress'),
    path('unit5/submit-sentence/', unit5Views.submit_sentence, name='submit-sentence'),
    path('unit5/assess-sentence/', unit5Views.assess_sentence, name='assess-sentence'),
    path('unit5/submit-fill/', unit5Views.submit_sentence_fill, name='submit-fill'),
    path('unit5/submit-build/', unit5Views.submit_sentence_build, name='unit5-submit-build'),
    path('unit5/sentence-targets/<uuid:profile_id>/', unit5Views.get_sentence_targets, name='sentence-targets'),

    # Unit 6 Speech Therapy (Conversation)
    path('unit6/progress/<uuid:profile_id>/', unit6Views.unit6_progress, name='unit6-progress'),
    path('unit6/submit-conversation/', unit6Views.submit_conversation, name='submit-conversation'),
    path('unit6/submit-story/', unit6Views.submit_story_completion, name='submit-story'),
    path('unit6/submit-qa/', unit6Views.submit_qa_attempt, name='submit-qa'),
    path('unit6/topics/<uuid:profile_id>/', unit6Views.get_conversation_topics, name='conversation-topics'),
    path('unit6/program-completion/<uuid:profile_id>/', unit6Views.get_program_completion, name='program-completion'),
]
