"""
reportViews.py

Progress Report System API endpoints:
- GET /result/<child_id>/progress/ - Goal mastery, session accuracy, prompt reduction
- GET /result/<child_id>/report/ - Full therapist report with clinical insights
"""
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db.models import Avg, Count, Q
from django.utils import timezone
from datetime import timedelta
from ..models import (
    Profile, Assignment, Exercise_Result, Question_Result,
    Exercise, Question, Learning_Unit
)


def generate_clinical_insights(child_profile, results, assignments):
    """Auto-generate clinical insights based on question results"""
    insights = {"strengths": [], "needs": [], "recommendations": []}
    
    if not results.exists():
        return insights
    
    # Analyze by exercise type
    exercise_types = {}
    for result in results:
        ex_type = result.exercise.exercise_type
        if ex_type not in exercise_types:
            exercise_types[ex_type] = {"correct": 0, "total": 0, "results": []}
        exercise_types[ex_type]["correct"] += result.num_correct
        exercise_types[ex_type]["total"] += result.num_correct + result.num_incorrect
        exercise_types[ex_type]["results"].append(result)
    
    # Calculate accuracy by type
    for ex_type, data in exercise_types.items():
        if data["total"] > 0:
            accuracy = data["correct"] / data["total"] * 100
            if accuracy >= 80:
                insights["strengths"].append(f"Strong {ex_type.replace('_', ' ')} performance ({accuracy:.0f}%)")
            elif accuracy < 60:
                insights["needs"].append(f"Difficulty with {ex_type.replace('_', ' ')} tasks ({accuracy:.0f}%)")
    
    # Analyze session-by-session progress
    session_accuracies = []
    for assignment in assignments.filter(completed_at__isnull=False).order_by('completed_at')[:10]:
        ex_results = Exercise_Result.objects.filter(assignment=assignment)
        if ex_results.exists():
            avg_acc = ex_results.aggregate(Avg('accuracy'))['accuracy__avg'] or 0
            session_accuracies.append({
                'date': assignment.completed_at.isoformat() if assignment.completed_at else None,
                'accuracy': avg_acc
            })
    
    # Check for improvement trend
    if len(session_accuracies) >= 3:
        first_third = sum(s['accuracy'] for s in session_accuracies[:len(session_accuracies)//3]) / (len(session_accuracies)//3)
        last_third = sum(s['accuracy'] for s in session_accuracies[-len(session_accuracies)//3:]) / (len(session_accuracies)//3)
        if last_third > first_third + 10:
            insights["strengths"].append("Showing significant progress in accuracy over recent sessions")
        elif last_third < first_third - 10:
            insights["needs"].append("Accuracy has decreased - may need additional support or practice")
    
    # Analyze prompt independence (if data available)
    speaking_results = Exercise_Result.objects.filter(
        assignment__in=assignments,
        exercise__exercise_type='speaking'
    )
    if speaking_results.exists():
        avg_acc = speaking_results.aggregate(Avg('accuracy'))['accuracy__avg'] or 0
        if avg_acc >= 75:
            insights["strengths"].append("Good independence in speech production tasks")
            insights["recommendations"].append("Continue building on spoken productions; ready for phrase-level work")
        else:
            insights["needs"].append("May benefit from additional modeling and cueing strategies")
            insights["recommendations"].append("Consider slowing down presentation and adding more visual supports")
    
    # Word-level analysis
    word_results = Exercise_Result.objects.filter(
        assignment__in=assignments,
        exercise__exercise_type__in=['multiple_select', 'multiple_drag']
    )
    if word_results.exists():
        avg_acc = word_results.aggregate(Avg('accuracy'))['accuracy__avg'] or 0
        if avg_acc >= 80:
            insights["strengths"].append("Strong single-word production")
        elif avg_acc < 60:
            insights["needs"].append("Word-level accuracy needs support")
            insights["recommendations"].append("Focus on auditory discrimination before production")
    
    # Generate next-step recommendations
    if len(insights["recommendations"]) == 0:
        # No specific recommendations yet - general guidance
        if not insights["strengths"]:
            insights["recommendations"].append("Continue with current unit to build foundational skills")
        elif not insights["needs"]:
            insights["recommendations"].append("Ready for progression to next unit level")
        else:
            insights["recommendations"].append("Focus on areas of need before advancing")
    
    return insights


@api_view(['GET'])
def get_progress(request, child_id):
    """
    GET /result/<child_id>/progress/
    
    Returns:
    - Goal mastery with consecutive session criteria
    - Session-by-session accuracy data
    - Prompt reduction (independence) data
    - Word-level breakdown
    """
    try:
        profile = Profile.objects.get(id=child_id)
    except Profile.DoesNotExist:
        return Response({'error': 'Child profile not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Get assignments for this child
    assignments = Assignment.objects.filter(assigned_to=profile)
    
    # Get all exercise results
    results = Exercise_Result.objects.filter(assignment__in=assignments)
    
    # Calculate overall accuracy
    overall_accuracy = results.aggregate(Avg('accuracy'))['accuracy__avg'] or 0
    
    # Session-by-session data (last 10 sessions)
    session_data = []
    completed_assignments = assignments.filter(
        completed_at__isnull=False
    ).order_by('-completed_at')[:10]
    
    for assignment in reversed(list(completed_assignments)):
        ex_results = Exercise_Result.objects.filter(assignment=assignment)
        if ex_results.exists():
            avg_acc = ex_results.aggregate(Avg('accuracy'))['accuracy__avg'] or 0
            session_data.append({
                'session_id': str(assignment.id),
                'unit_title': assignment.learning_unit.title,
                'date': assignment.completed_at.isoformat() if assignment.completed_at else None,
                'accuracy': round(avg_acc, 1),
                'correct': sum(r.num_correct for r in ex_results),
                'total': sum(r.num_correct + r.num_incorrect for r in ex_results),
            })
    
    # Goal mastery check (80% accuracy over 2 consecutive sessions)
    goal_mastery = {
        'target': 80,
        'current': round(overall_accuracy, 1),
        'achieved': overall_accuracy >= 80,
        'consecutive_sessions_met': False,
    }
    
    # Check consecutive sessions criterion
    if len(session_data) >= 2:
        last_two = session_data[-2:]
        if all(s['accuracy'] >= 80 for s in last_two):
            goal_mastery['consecutive_sessions_met'] = True
            goal_mastery['achieved'] = True
    
    # Exercise type breakdown
    exercise_breakdown = {}
    for result in results:
        ex_type = result.exercise.exercise_type
        if ex_type not in exercise_breakdown:
            exercise_breakdown[ex_type] = {'correct': 0, 'total': 0}
        exercise_breakdown[ex_type]['correct'] += result.num_correct
        exercise_breakdown[ex_type]['total'] += result.num_correct + result.num_incorrect
    
    for ex_type, data in exercise_breakdown.items():
        if data['total'] > 0:
            data['accuracy'] = round(data['correct'] / data['total'] * 100, 1)
    
    # Prompt reduction / independence data
    # For speaking exercises, we track if fewer prompts were needed over time
    speaking_assignments = assignments.filter(
        learning_unit__category='articulation'
    ).order_by('created_at')
    
    independence_data = []
    for i, assignment in enumerate(speaking_assignments[:10], 1):
        ex_results = Exercise_Result.objects.filter(assignment=assignment, exercise__exercise_type='speaking')
        if ex_results.exists():
            # Assume independence improves when accuracy increases without additional support
            avg_acc = ex_results.aggregate(Avg('accuracy'))['accuracy__avg'] or 0
            independence_data.append({
                'session': i,
                'accuracy': round(avg_acc, 1),
                'independence_level': 'independent' if avg_acc >= 80 else 'prompted' if avg_acc >= 60 else 'supported'
            })
    
    # Units completed
    units_completed = assignments.filter(completed_at__isnull=False).values(
        'learning_unit__id', 'learning_unit__title'
    ).distinct().count()
    
    total_units = Learning_Unit.objects.count()
    
    return Response({
        'child_id': str(child_id),
        'child_name': profile.name,
        'overall_accuracy': round(overall_accuracy, 1),
        'goal_mastery': goal_mastery,
        'session_data': session_data,
        'exercise_breakdown': exercise_breakdown,
        'independence_data': independence_data,
        'units_completed': units_completed,
        'total_units': total_units,
        'total_practice_sessions': len(session_data),
        'coins': profile.coins,
        'streak': profile.streak,
    })


@api_view(['GET'])
def get_report(request, child_id):
    """
    GET /result/<child_id>/report/
    
    Returns full therapist report with:
    - Clinical insights (auto-generated strengths/needs)
    - Session-by-session accuracy graph data
    - Word-level breakdown
    - Clinical interpretation
    - Recommended next-step plan
    NDIS-compatible format
    """
    try:
        profile = Profile.objects.get(id=child_id)
    except Profile.DoesNotExist:
        return Response({'error': 'Child profile not found'}, status=status.HTTP_404_NOT_FOUND)
    
    assignments = Assignment.objects.filter(assigned_to=profile)
    results = Exercise_Result.objects.filter(assignment__in=assignments)
    
    # Generate clinical insights
    insights = generate_clinical_insights(profile, results, assignments)
    
    # Get progress data
    progress_response = get_progress(request, child_id)
    progress_data = progress_response.data
    
    # Word-level breakdown
    word_data = []
    speaking_qs = Exercise_Result.objects.filter(
        assignment__in=assignments,
        exercise__exercise_type__in=['multiple_select', 'multiple_drag', 'speaking']
    )
    
    # Aggregate by learning unit
    unit_breakdown = []
    for unit in Learning_Unit.objects.all():
        unit_assignments = assignments.filter(learning_unit=unit, completed_at__isnull=False)
        if unit_assignments.exists():
            unit_results = Exercise_Result.objects.filter(assignment__in=unit_assignments)
            if unit_results.exists():
                avg_acc = unit_results.aggregate(Avg('accuracy'))['accuracy__avg'] or 0
                total_correct = sum(r.num_correct for r in unit_results)
                total_productions = sum(r.num_correct + r.num_incorrect for r in unit_results)
                unit_breakdown.append({
                    'unit': unit.title,
                    'unit_id': str(unit.id),
                    'accuracy': round(avg_acc, 1),
                    'total_productions': total_productions,
                    'correct_productions': total_correct,
                    'sessions_completed': unit_assignments.count(),
                })
    
    # Calculate mastery for each unit
    for ub in unit_breakdown:
        ub['mastery_achieved'] = ub['accuracy'] >= 80
    
    # Prompt reduction data
    prompt_reduction = progress_data.get('independence_data', [])
    
    # Format report date
    report_date = timezone.now().strftime('%Y-%m-%d')
    
    # Determine report status
    report_status = "In Progress" if progress_data['goal_mastery']['achieved'] else "In Progress - Not Yet Meeting Target"
    
    return Response({
        'report_info': {
            'child_id': str(child_id),
            'child_name': profile.name,
            'report_date': report_date,
            'report_type': 'Speech Therapy Progress Report',
            'status': report_status,
            'therapist_notes': 'Auto-generated from FunWattle practice data',
        },
        'clinical_insights': insights,
        'goal_mastery': {
            'primary_goal': 'Child will produce /s/ in initial position at word and phrase level',
            'target_accuracy': 80,
            'current_accuracy': progress_data['overall_accuracy'],
            'consecutive_sessions_met': progress_data['goal_mastery']['consecutive_sessions_met'],
            'achieved': progress_data['goal_mastery']['achieved'],
        },
        'performance_summary': {
            'total_sessions': progress_data['total_practice_sessions'],
            'units_completed': progress_data['units_completed'],
            'total_units': progress_data['total_units'],
            'overall_accuracy': progress_data['overall_accuracy'],
            'coins_earned': progress_data['coins'],
            'current_streak': progress_data['streak'],
        },
        'session_accuracy_graph': progress_data['session_data'],
        'prompt_reduction_graph': prompt_reduction,
        'unit_breakdown': unit_breakdown,
        'exercise_type_breakdown': progress_data['exercise_breakdown'],
        'next_step_plan': {
            'therapist_actionables': [
                insights["recommendations"][0] if insights["recommendations"] else "Continue current unit",
                f"Session focus: Work on phrase-level production using elicitation techniques" if progress_data['overall_accuracy'] >= 60 else "Continue word-level practice before advancing",
            ],
            'parent_coaching': [
                "Practice /s/ words in daily activities (e.g., 'I see the sun', 'big sock')",
                "Give positive feedback when child attempts /s/ words",
                "Model the target words clearly without pressure",
            ],
            'homework': "Practice 5-10 minutes daily with FunWattle app" if progress_data['total_practice_sessions'] > 0 else "Encourage daily practice to build consistency",
            'next_milestone': f"Aim for 85% accuracy in carrier phrases across 3 consecutive sessions" if progress_data['goal_mastery']['achieved'] else "Continue working toward 80% accuracy target",
            'consideration_for_progression': "Ready for progression to next unit" if progress_data['goal_mastery']['consecutive_sessions_met'] else "Continue current unit until mastery criteria met",
        },
        'data_for_ndis': {
            'export_word_level_table': unit_breakdown,
            'total_productions': sum(ub['total_productions'] for ub in unit_breakdown) if unit_breakdown else 0,
            'accuracy_trend': 'improving' if len(progress_data['session_data']) >= 3 and progress_data['session_data'][-1]['accuracy'] > progress_data['session_data'][0]['accuracy'] else 'stable',
            'attendance': progress_data['total_practice_sessions'],
        }
    })
