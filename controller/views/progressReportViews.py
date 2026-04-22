"""
Progress Report Views
Task 3: Generate Parent and Therapist reports
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Avg, Count, Q
from datetime import timedelta
from django.utils import timezone
import json

# Import models - adjust based on actual model location
try:
    from controller.models import ChildProfile
except ImportError:
    ChildProfile = None


def generate_parent_report(child_profile, unit_id=None):
    """Generate parent-friendly progress report"""
    
    # Get recent session results (last 5 sessions)
    sessions = child_profile.session_results.filter(
        unit_id=unit_id
    ).order_by('-created_at')[:5] if child_profile else []
    
    if not sessions:
        return {
            'error': 'No sessions found'
        }
    
    # Calculate metrics
    total_sessions = len(sessions)
    avg_accuracy = sum(s.accuracy for s in sessions) / total_sessions if total_sessions > 0 else 0
    
    # Determine trend
    if total_sessions >= 2:
        recent_avg = sum(s.accuracy for s in sessions[:2]) / 2
        older_avg = sum(s.accuracy for s in sessions[2:]) / (total_sessions - 2) if total_sessions > 2 else recent_avg
        if recent_avg > older_avg + 5:
            trend = 'improving'
        elif recent_avg < older_avg - 5:
            trend = 'declining'
        else:
            trend = 'stable'
    else:
        trend = 'stable'
    
    # Simple strengths/needs
    strengths = []
    needs = []
    recommendations = []
    
    if avg_accuracy >= 80:
        strengths.append('Great accuracy in /s/ sound production!')
        recommendations.append('Ready to move to more complex words')
    elif avg_accuracy >= 60:
        strengths.append('Good progress with practice!')
        needs.append('Continue practicing /s/ words')
        recommendations.append('Practice daily for 10 minutes')
    else:
        needs.append('Needs more practice with /s/ sound')
        recommendations.append('Try shorter practice sessions more frequently')
    
    # Build report
    report = {
        'type': 'parent',
        'child_name': child_profile.name if child_profile else 'Child',
        'unit_id': unit_id,
        'summary': {
            'total_practice_sessions': total_sessions,
            'average_accuracy': round(avg_accuracy, 1),
            'total_coins': sum(s.coins_earned for s in sessions),
            'total_stars': sum(s.stars_earned for s in sessions),
        },
        'progress': {
            'trend': trend,
            'message': _get_trend_message(trend, avg_accuracy)
        },
        'highlights': strengths,
        'areas_to_work_on': needs,
        'recommendations': recommendations,
        'next_steps': 'Keep practicing! Try to do at least one session per day.',
    }
    
    return report


def generate_therapist_report(child_profile, unit_id=None):
    """Generate professional therapist report (NDIS compatible)"""
    
    # Get more comprehensive data (last 10 sessions)
    sessions = child_profile.session_results.filter(
        unit_id=unit_id
    ).order_by('-created_at')[:10] if child_profile else []
    
    if not sessions:
        return {'error': 'No sessions found'}
    
    total_sessions = len(sessions)
    
    # Calculate metrics
    avg_accuracy = sum(s.accuracy for s in sessions) / total_sessions if total_sessions > 0 else 0
    
    # Goal mastery: ≥80% across 2 consecutive sessions
    consecutive_80 = 0
    consecutive_sessions = 0
    for s in sessions:
        if s.accuracy >= 80:
            consecutive_sessions += 1
            if consecutive_sessions >= 2:
                consecutive_80 += 1
                consecutive_sessions = 0
        else:
            consecutive_sessions = 0
    
    goal_mastery = consecutive_80 >= 1
    
    # Prompt reduction (independence)
    if total_sessions >= 2:
        recent_prompts = sum(s.prompt_level for s in sessions[:2]) / 2
        older_prompts = sum(s.prompt_level for s in sessions[2:]) / min(total_sessions - 2, 8)
        prompt_reduction = ((older_prompts - recent_prompts) / older_prompts * 100) if older_prompts > 0 else 0
    else:
        prompt_reduction = 0
    
    # Clinical insights
    strengths = []
    needs = []
    
    if avg_accuracy >= 80:
        strengths.append('Strong single-word production of /s/ initial position')
        strengths.append('Consistent accuracy across sessions')
    if prompt_reduction > 20:
        strengths.append('Significant prompt fading success - increasing independence')
    
    if avg_accuracy < 60:
        needs.append('Difficulty with /s/ sound production - may need tactile cues')
    if any(s.accuracy < 50 for s in sessions[:3]):
        needs.append('Reduced accuracy in recent sessions - consider return to simpler targets')
    if prompt_reduction < 0:
        needs.append('Increased prompting required - may indicate fatigue or difficulty')
    
    # Recommendations
    recommendations = []
    next_focus = ''
    
    if goal_mastery:
        recommendations.append('Goal met - recommend progression to medial /s/ or phrase level')
        next_focus = 'Work on /s/ in phrase level (e.g., "big sun", "red sock")'
    else:
        recommendations.append('Continue current level with focus on increasing accuracy')
        next_focus = 'Target: ≥80% accuracy with minimal prompts before progression'
    
    if avg_accuracy >= 60 and avg_accuracy < 80:
        recommendations.append('Consider increased practice frequency (daily vs weekly)')
    
    # Word-level breakdown (if available)
    word_breakdown = []
    for session in sessions[:3]:
        for word_result in session.word_results.all():
            word_breakdown.append({
                'word': word_result.word,
                'attempts': word_result.attempts,
                'correct': word_result.correct,
                'accuracy': word_result.accuracy
            })
    
    # Build professional report
    report = {
        'type': 'therapist',
        'report_metadata': {
            'child_name': child_profile.name if child_profile else 'Unknown',
            'child_id': str(child_profile.id) if child_profile else 'Unknown',
            'unit_id': unit_id,
            'report_date': timezone.now().strftime('%Y-%m-%d'),
            'total_sessions_analyzed': total_sessions,
        },
        'goal_mastery': {
            'achieved': goal_mastery,
            'criterion': '≥80% accuracy across 2 consecutive sessions',
            'consecutive_80_count': consecutive_80,
        },
        'performance_metrics': {
            'average_accuracy': round(avg_accuracy, 1),
            'sessions_meeting_80_percent': sum(1 for s in sessions if s.accuracy >= 80),
            'total_sessions': total_sessions,
        },
        'independence_metrics': {
            'prompt_reduction_percentage': round(prompt_reduction, 1),
            'interpretation': _get_prompt_interpretation(prompt_reduction),
        },
        'clinical_insights': {
            'strengths': strengths,
            'needs': needs,
        },
        'word_level_breakdown': word_breakdown[:20],  # Limit to 20 words
        'recommendations': recommendations,
        'next_session_plan': {
            'focus': next_focus,
            'duration_recommended': '20 minutes targeted practice',
            'activities': ['Word-level production', 'Phrase-level practice', 'Minimal cueing'],
        },
        'ndis_funding_notes': {
            'exportable': True,
            'data_included': ['Accuracy metrics', 'Goal progress', 'Session frequency'],
            'clinical_defensible': True,
        }
    }
    
    return report


def _get_trend_message(trend, accuracy):
    messages = {
        'improving': f'Great progress! Accuracy is improving ({accuracy:.0f}% average)',
        'declining': 'Accuracy has decreased slightly. Try shorter, more frequent sessions.',
        'stable': f'Steady progress! Keep up the great work ({accuracy:.0f}% average).'
    }
    return messages.get(trend, '')


def _get_prompt_interpretation(reduction):
    if reduction > 30:
        return 'Excellent independence growth - minimal prompting required'
    elif reduction > 0:
        return 'Good progress toward independence'
    elif reduction == 0:
        return 'Stable prompting level'
    else:
        return 'May need additional support or shorter sessions'


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def generate_report(request):
    """API endpoint to generate progress report"""
    
    child_id = request.query_params.get('child_id')
    report_type = request.query_params.get('type', 'parent')  # 'parent' or 'therapist'
    unit_id = request.query_params.get('unit_id')
    
    if not child_id:
        return Response(
            {'error': 'child_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        if ChildProfile:
            child_profile = ChildProfile.objects.get(id=child_id, parent=request.user)
        else:
            # Mock for now
            child_profile = None
            
        if report_type == 'parent':
            report_data = generate_parent_report(child_profile, unit_id)
        else:
            report_data = generate_therapist_report(child_profile, unit_id)
        
        return Response(report_data)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_child_progress_summary(request):
    """Get quick overview for dashboard"""
    
    child_id = request.query_params.get('child_id')
    
    if not child_id:
        return Response(
            {'error': 'child_id is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        # Mock data for now
        summary = {
            'did_they_practice': True,
            'is_accuracy_improving': True,
            'current_accuracy': 72.5,
            'accuracy_trend': 'improving',
            'level_breakdown': {
                'sound_isolation': 85,
                'syllables': 78,
                'words': 65,
                'phrases': 45,
                'sentences': 30,
            },
            'focus_area': 'words',
            'next_recommended': 'Continue with word-level practice'
        }
        
        return Response(summary)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
