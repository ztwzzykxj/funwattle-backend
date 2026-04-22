"""
populate_documents.py

Populates the RAG (Retrieval-Augmented Generation) knowledge base with
speech therapy resources and educational content.

This data is used by the AI to provide context-aware feedback to children
during speech therapy sessions.

Usage:
    python populate_documents.py
    python populate_documents.py --rebuild  # Clear existing and repopulate
"""

import os
import sys
import django

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')

# Setup Django
django.setup()

from controller.models import Rag_Context
from django.conf import settings


# Default speech therapy knowledge base
DEFAULT_DOCUMENTS = [
    {
        "source_name": "Speech Sound Development Chart",
        "source_url": "https://www.speechtherapy.com.au/sounds",
        "content_chunk": "Children typically develop speech sounds in a predictable order. By age 3, most children can say: m, n, b, p, d, t, h, w, k, g. By age 4-5, they should be able to say: f, v, s, z, l, sh, ch, j, r. The 'r' sound is often one of the last to develop, typically around age 5-6."
    },
    {
        "source_name": "Pronunciation Tips - R Sound",
        "source_url": "https://www.speechtherapy.com.au/r-sound",
        "content_chunk": "To produce the 'r' sound, the tongue needs to be pulled back in the mouth, with the sides of the tongue touching the upper molars. The lips should be slightly rounded. Practice exercises: 'lar lar lar', 'rar rar rar', 'red robin', 'rainbow'."
    },
    {
        "source_name": "Pronunciation Tips - S Sound",
        "source_url": "https://www.speechtherapy.com.au/s-sound",
        "content_chunk": "The 's' sound is produced by placing the tip of the tongue behind the upper front teeth, with the sides of the tongue touching the upper molars. Air should flow continuously over the tongue. Practice: 'ssss', 'sun', 'sea', 'see', 'sip', 'soup', 'bus', 'kiss'."
    },
    {
        "source_name": "Pronunciation Tips - TH Sound",
        "source_url": "https://www.speechtherapy.com.au/th-sound",
        "content_chunk": "The 'th' sound requires placing the tongue between the teeth (for 'think' and 'this') or touching the back of the upper front teeth (for 'thin' and 'thing'). Practice: 'the', 'this', 'that', 'there', 'they', 'them', 'think', 'three'."
    },
    {
        "source_name": "Language Building Activities",
        "source_url": "https://www.speechtherapy.com.au/activities",
        "content_chunk": "Language building activities for children include: naming objects in pictures, describing what happens in a story, answering 'what', 'where', 'when', 'why' questions, playing 'I Spy', retelling simple stories, and having conversations about daily activities."
    },
    {
        "source_name": "Articulation Practice Words",
        "source_url": "https://www.speechtherapy.com.au/word-lists",
        "content_chunk": "Articulation practice word lists by sound: P: pen, pig, cup, pop, apple. B: boy, ball, bubble, cab, web. T: tree, tie, cat, hot, letter. D: dog, duck, bed, add, honey. K: car, key, cake, book, back. G: go, gate, big, dog, egg."
    },
    {
        "source_name": "Fluency Tips",
        "source_url": "https://www.stuttering.org.au/tips",
        "content_chunk": "Tips for smoother speech: Speak slowly and relaxed. Take deep breaths before speaking. Use short sentences. Pause between thoughts. Don't interrupt or finish sentences. Be patient and listen. Practice reading aloud in a calm environment."
    },
    {
        "source_name": "Voice Care",
        "source_url": "https://www.speechtherapy.com.au/voice-care",
        "content_chunk": "Voice care tips for children: Drink plenty of water. Avoid screaming or yelling. Rest your voice when sick. Use a comfortable speaking volume. Avoid whispering (it strains vocal cords). Do warm-up exercises before extended speaking."
    },
    {
        "source_name": "Comprehension Strategies",
        "source_url": "https://www.speechtherapy.com.au/comprehension",
        "content_chunk": "Reading comprehension strategies: Look at pictures for clues. Ask questions before, during, and after reading. Make predictions about what might happen. Connect stories to personal experiences. Retell the story in own words. Identify main characters and setting."
    },
    {
        "source_name": "Early Intervention Importance",
        "source_url": "https://www.speechtherapy.com.au/early-intervention",
        "content_chunk": "Early intervention is crucial for speech and language development. The earlier a speech sound disorder is addressed, the better the outcomes. Most children benefit from therapy before starting school. Parents are encouraged to seek assessment if speech is unclear after age 3."
    }
]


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


def populate_documents(documents=None, rebuild=False):
    """Populate Rag_Context table with knowledge base documents"""
    if documents is None:
        documents = DEFAULT_DOCUMENTS
    
    client = get_openai_client()
    
    if rebuild:
        print("Clearing existing RAG context...")
        Rag_Context.objects.all().delete()
    
    created_count = 0
    for doc in documents:
        print(f"Processing: {doc['source_name']}...")
        
        # Generate embedding for content
        embedding = generate_embedding(client, doc['content_chunk'])
        
        # Save to database
        Rag_Context.objects.create(
            source_name=doc['source_name'],
            source_url=doc.get('source_url', ''),
            content_chunk=doc['content_chunk'],
            embedding=embedding
        )
        created_count += 1
    
    print(f"\nDone! Created {created_count} RAG context entries")


def search_context(query, top_k=3):
    """Search RAG context for relevant information"""
    client = get_openai_client()
    
    # Generate embedding for query
    query_embedding = generate_embedding(client, query)
    
    # Get all contexts
    contexts = Rag_Context.objects.all()
    
    # Calculate similarity scores
    import numpy as np
    results = []
    
    for ctx in contexts:
        ctx_embedding = np.array(ctx.embedding)
        query_emb = np.array(query_embedding)
        
        similarity = np.dot(ctx_embedding, query_emb) / (
            np.linalg.norm(ctx_embedding) * np.linalg.norm(query_emb)
        )
        
        results.append({
            'source': ctx.source_name,
            'content': ctx.content_chunk,
            'score': similarity
        })
    
    # Sort by similarity and return top_k
    results.sort(key=lambda x: x['score'], reverse=True)
    return results[:top_k]


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Populate RAG knowledge base')
    parser.add_argument('--rebuild', action='store_true', help='Clear and rebuild all documents')
    parser.add_argument('--search', type=str, help='Search the knowledge base')
    parser.add_argument('--top-k', type=int, default=3, help='Number of results to return')
    
    args = parser.parse_args()
    
    if args.search:
        results = search_context(args.search, args.top_k)
        print(f"\nSearch results for: {args.search}")
        for i, r in enumerate(results, 1):
            print(f"\n{i}. [{r['score']:.3f}] {r['source']}")
            print(f"   {r['content'][:200]}...")
    else:
        populate_documents(rebuild=args.rebuild)
