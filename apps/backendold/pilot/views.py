from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from .models import (
    PilotProgram, PilotParticipant, PilotFeedback, CaseStudy, 
    PilotMetrics, PilotOnboarding, PilotSuccessStory
)
import json


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pilot_programs_list(request):
    """Get list of pilot programs"""
    programs = PilotProgram.objects.all()
    data = []
    for program in programs:
        data.append({
            'id': program.id,
            'name': program.name,
            'description': program.description,
            'status': program.status,
            'start_date': program.start_date,
            'end_date': program.end_date,
            'target_participants': program.target_participants,
            'success_metrics': program.success_metrics,
            'success_threshold': program.success_threshold,
            'created_at': program.created_at,
            'updated_at': program.updated_at,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pilot_program_detail(request, program_id):
    """Get pilot program detail"""
    program = get_object_or_404(PilotProgram, id=program_id)
    
    # Get participants count
    participants_count = program.participants.count()
    
    data = {
        'id': program.id,
        'name': program.name,
        'description': program.description,
        'status': program.status,
        'start_date': program.start_date,
        'end_date': program.end_date,
        'target_participants': program.target_participants,
        'current_participants': participants_count,
        'success_metrics': program.success_metrics,
        'success_threshold': program.success_threshold,
        'created_by': program.created_by.username,
        'created_at': program.created_at,
        'updated_at': program.updated_at,
    }
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pilot_participants_list(request, program_id):
    """Get list of pilot participants for a program"""
    program = get_object_or_404(PilotProgram, id=program_id)
    participants = program.participants.all()
    
    data = []
    for participant in participants:
        data.append({
            'id': participant.id,
            'tenant': participant.tenant.name,
            'primary_contact': participant.primary_contact.username,
            'status': participant.status,
            'invited_at': participant.invited_at,
            'accepted_at': participant.accepted_at,
            'onboarded_at': participant.onboarded_at,
            'completed_at': participant.completed_at,
            'feedback_score': participant.feedback_score,
            'would_recommend': participant.would_recommend,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pilot_participant_detail(request, participant_id):
    """Get pilot participant detail"""
    participant = get_object_or_404(PilotParticipant, id=participant_id)
    
    data = {
        'id': participant.id,
        'program': participant.program.name,
        'tenant': participant.tenant.name,
        'primary_contact': participant.primary_contact.username,
        'status': participant.status,
        'invited_at': participant.invited_at,
        'accepted_at': participant.accepted_at,
        'onboarded_at': participant.onboarded_at,
        'completed_at': participant.completed_at,
        'feedback_score': participant.feedback_score,
        'feedback_comments': participant.feedback_comments,
        'would_recommend': participant.would_recommend,
        'created_at': participant.created_at,
        'updated_at': participant.updated_at,
    }
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pilot_feedback_list(request, participant_id):
    """Get pilot feedback for a participant"""
    participant = get_object_or_404(PilotParticipant, id=participant_id)
    feedback = participant.feedback.all()
    
    data = []
    for item in feedback:
        data.append({
            'id': item.id,
            'feedback_type': item.feedback_type,
            'content': item.content,
            'ease_of_use': item.ease_of_use,
            'feature_completeness': item.feature_completeness,
            'performance': item.performance,
            'support_quality': item.support_quality,
            'suggestions': item.suggestions,
            'pain_points': item.pain_points,
            'feature_requests': item.feature_requests,
            'submitted_at': item.submitted_at,
            'submitted_by': item.submitted_by.username,
        })
    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_pilot_feedback(request, participant_id):
    """Submit pilot feedback"""
    participant = get_object_or_404(PilotParticipant, id=participant_id)
    
    feedback = PilotFeedback.objects.create(
        participant=participant,
        feedback_type=request.data.get('feedback_type', 'ad_hoc'),
        content=request.data.get('content', ''),
        ease_of_use=request.data.get('ease_of_use', 3),
        feature_completeness=request.data.get('feature_completeness', 3),
        performance=request.data.get('performance', 3),
        support_quality=request.data.get('support_quality', 3),
        suggestions=request.data.get('suggestions', ''),
        pain_points=request.data.get('pain_points', ''),
        feature_requests=request.data.get('feature_requests', ''),
        submitted_by=request.user
    )
    
    return Response({
        'message': 'Feedback submitted successfully',
        'feedback_id': feedback.id
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def case_studies_list(request):
    """Get list of case studies"""
    case_studies = CaseStudy.objects.all()
    data = []
    for case_study in case_studies:
        data.append({
            'id': case_study.id,
            'title': case_study.title,
            'subtitle': case_study.subtitle,
            'participant': case_study.participant.tenant.name,
            'industry': case_study.industry,
            'company_size': case_study.company_size,
            'use_case': case_study.use_case,
            'status': case_study.status,
            'created_at': case_study.created_at,
            'published_at': case_study.published_at,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def case_study_detail(request, case_study_id):
    """Get case study detail"""
    case_study = get_object_or_404(CaseStudy, id=case_study_id)
    
    data = {
        'id': case_study.id,
        'title': case_study.title,
        'subtitle': case_study.subtitle,
        'content': case_study.content,
        'executive_summary': case_study.executive_summary,
        'participant': case_study.participant.tenant.name,
        'industry': case_study.industry,
        'company_size': case_study.company_size,
        'use_case': case_study.use_case,
        'time_saved': case_study.time_saved,
        'cost_savings': case_study.cost_savings,
        'efficiency_gains': case_study.efficiency_gains,
        'before_metrics': case_study.before_metrics,
        'after_metrics': case_study.after_metrics,
        'testimonial_quote': case_study.testimonial_quote,
        'testimonial_author': case_study.testimonial_author,
        'testimonial_title': case_study.testimonial_title,
        'testimonial_company': case_study.testimonial_company,
        'status': case_study.status,
        'approved_by': case_study.approved_by.username if case_study.approved_by else None,
        'approved_at': case_study.approved_at,
        'created_at': case_study.created_at,
        'updated_at': case_study.updated_at,
        'published_at': case_study.published_at,
    }
    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_case_study(request, case_study_id):
    """Approve case study"""
    case_study = get_object_or_404(CaseStudy, id=case_study_id)
    
    case_study.status = 'approved'
    case_study.approved_by = request.user
    case_study.approved_at = timezone.now()
    case_study.save()
    
    return Response({
        'message': 'Case study approved successfully',
        'case_study_id': case_study.id
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pilot_metrics_list(request):
    """Get pilot metrics"""
    metrics = PilotMetrics.objects.all()
    data = []
    for metric in metrics:
        data.append({
            'id': metric.id,
            'participant': metric.participant.tenant.name,
            'metric_name': metric.metric_name,
            'metric_value': metric.metric_value,
            'metric_unit': metric.metric_unit,
            'measurement_date': metric.measurement_date,
            'baseline_value': metric.baseline_value,
            'target_value': metric.target_value,
            'created_at': metric.created_at,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def participant_metrics(request, participant_id):
    """Get metrics for a specific participant"""
    participant = get_object_or_404(PilotParticipant, id=participant_id)
    metrics = participant.metrics.all()
    
    data = []
    for metric in metrics:
        data.append({
            'id': metric.id,
            'metric_name': metric.metric_name,
            'metric_value': metric.metric_value,
            'metric_unit': metric.metric_unit,
            'measurement_date': metric.measurement_date,
            'baseline_value': metric.baseline_value,
            'target_value': metric.target_value,
            'created_at': metric.created_at,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def pilot_onboarding(request, participant_id):
    """Get pilot onboarding steps for a participant"""
    participant = get_object_or_404(PilotParticipant, id=participant_id)
    onboarding_steps = participant.onboarding_steps.all()
    
    data = []
    for step in onboarding_steps:
        data.append({
            'id': step.id,
            'step_name': step.step_name,
            'step_description': step.step_description,
            'status': step.status,
            'started_at': step.started_at,
            'completed_at': step.completed_at,
            'due_date': step.due_date,
            'documentation_url': step.documentation_url,
            'video_url': step.video_url,
            'checklist_items': step.checklist_items,
            'order': step.order,
        })
    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_onboarding_step(request, participant_id, step_id):
    """Complete an onboarding step"""
    participant = get_object_or_404(PilotParticipant, id=participant_id)
    step = get_object_or_404(PilotOnboarding, id=step_id, participant=participant)
    
    step.status = 'completed'
    step.completed_at = timezone.now()
    step.save()
    
    return Response({
        'message': 'Onboarding step completed successfully',
        'step_id': step.id
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def success_stories_list(request):
    """Get list of success stories"""
    stories = PilotSuccessStory.objects.all()
    data = []
    for story in stories:
        data.append({
            'id': story.id,
            'title': story.title,
            'story': story.story,
            'business_impact': story.business_impact,
            'technical_impact': story.technical_impact,
            'user_feedback': story.user_feedback,
            'screenshot_url': story.screenshot_url,
            'video_url': story.video_url,
            'participant': story.participant.tenant.name,
            'is_featured': story.is_featured,
            'created_at': story.created_at,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def success_story_detail(request, story_id):
    """Get success story detail"""
    story = get_object_or_404(PilotSuccessStory, id=story_id)
    
    data = {
        'id': story.id,
        'title': story.title,
        'story': story.story,
        'business_impact': story.business_impact,
        'technical_impact': story.technical_impact,
        'user_feedback': story.user_feedback,
        'screenshot_url': story.screenshot_url,
        'video_url': story.video_url,
        'participant': story.participant.tenant.name,
        'is_featured': story.is_featured,
        'created_at': story.created_at,
    }
    return Response(data)
