"""
populate_question_embeddings.py

Generates embeddings for expected answers in questions using Azure OpenAI.
Run this script to populate the Question_Embedding table with vector representations
of expected answers for speech assessment comparison.

Usage:
    python populate_question_embeddings.py
"""

import os
import sys
import django

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

# Setup Django
django.setup()

from controller.models import Question, Question_Embedding
from django.conf import settings


def get_openai_client():
    """Create Azure OpenAI client"""
    from openai import AzureOpenAI
    
    return AzureOpenAI(
        api_key=settings.AZURE_OPENAI_KEY,
        api_version="2024-02-01",
        azure_endpoint=settings.AZURE_OPENAI_EMB_ENDPOINT
    )


def generate_embedding(client, text):
    """Generate embedding for text using Azure OpenAI"""
    response = client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    return response.data[0].embedding


def populate_embeddings(force=False):
    """Populate Question_Embedding table for all questions without embeddings"""
    client = get_openai_client()
    
    # Get all questions
    questions = Question.objects.all()
    
    created_count = 0
    skipped_count = 0
    
    for question in questions:
        # Skip if embedding already exists (unless force=True)
        if not force and Question_Embedding.objects.filter(question=question).exists():
            skipped_count += 1
            continue
        
        # Extract expected answer from question data
        question_data = question.question_data
        expected_answer = question_data.get('expectedAnswer') or question_data.get('expected_answer')
        
        if not expected_answer:
            print(f"Warning: No expected answer for question {question.id} ({question})")
            continue
        
        # Generate embedding
        print(f"Processing: {question}...")
        embedding = generate_embedding(client, expected_answer)
        
        # Save to database
        Question_Embedding.objects.create(
            question=question,
            expected_answer_text=expected_answer,
            embedding=embedding
        )
        created_count += 1
    
    print(f"\nDone! Created: {created_count}, Skipped: {skipped_count}")


def list_questions_without_embeddings():
    """List all questions that don't have embeddings yet"""
    questions = Question.objects.all()
    missing = []
    
    for question in questions:
        if not Question_Embedding.objects.filter(question=question).exists():
            question_data = question.question_data
            expected_answer = question_data.get('expectedAnswer') or question_data.get('expected_answer')
            missing.append({
                'id': question.id,
                'title': str(question),
                'expected_answer': expected_answer
            })
    
    print(f"\nQuestions without embeddings: {len(missing)}")
    for q in missing:
        print(f"  - {q['id']}: {q['title']}")
        if q['expected_answer']:
            print(f"    Expected: {q['expected_answer'][:50]}...")
    
    return missing


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Populate question embeddings')
    parser.add_argument('--force', action='store_true', help='Regenerate existing embeddings')
    parser.add_argument('--list', action='store_true', help='List questions without embeddings')
    
    args = parser.parse_args()
    
    if args.list:
        list_questions_without_embeddings()
    else:
        populate_embeddings(force=args.force)
