from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
import json
import logging

from .gdpr_models import (
    DataSubject, DataProcessingActivity, DataBreach, 
    DataSubjectRequest, ConsentRecord, DataRetentionPolicy,
    PrivacyImpactAssessment
)
from tenants.models import Tenant

logger = logging.getLogger(__name__)


class GDPRComplianceView(View):
    """
    GDPR Compliance Dashboard
    """
    
    def get(self, request):
        """Get GDPR compliance status and metrics"""
        tenant = getattr(request, 'tenant', None)
        
        if not tenant:
            return JsonResponse({'error': 'Tenant context required'}, status=400)
        
        # Data subjects count
        data_subjects_count = DataSubject.objects.filter(tenant=tenant).count()
        active_consents = DataSubject.objects.filter(
            tenant=tenant, 
            consent_status='given'
        ).count()
        
        # Processing activities
        processing_activities = DataProcessingActivity.objects.filter(tenant=tenant).count()
        
        # Data breaches
        recent_breaches = DataBreach.objects.filter(
            tenant=tenant,
            detected_at__gte=timezone.now() - timedelta(days=30)
        ).count()
        
        # Pending requests
        pending_requests = DataSubjectRequest.objects.filter(
            data_subject__tenant=tenant,
            status__in=['received', 'processing']
        ).count()
        
        # Compliance score calculation
        compliance_score = self.calculate_compliance_score(tenant)
        
        return JsonResponse({
            'compliance_score': compliance_score,
            'data_subjects': {
                'total': data_subjects_count,
                'active_consents': active_consents,
                'consent_rate': (active_consents / data_subjects_count * 100) if data_subjects_count > 0 else 0
            },
            'processing_activities': processing_activities,
            'recent_breaches': recent_breaches,
            'pending_requests': pending_requests,
            'last_updated': timezone.now().isoformat()
        })
    
    def calculate_compliance_score(self, tenant):
        """Calculate GDPR compliance score (0-100)"""
        score = 0
        max_score = 100
        
        # Data subjects with consent (20 points)
        total_subjects = DataSubject.objects.filter(tenant=tenant).count()
        consented_subjects = DataSubject.objects.filter(
            tenant=tenant, 
            consent_status='given'
        ).count()
        
        if total_subjects > 0:
            consent_score = (consented_subjects / total_subjects) * 20
            score += consent_score
        
        # Processing activities documented (20 points)
        activities_count = DataProcessingActivity.objects.filter(tenant=tenant).count()
        if activities_count > 0:
            score += 20
        
        # No recent breaches (20 points)
        recent_breaches = DataBreach.objects.filter(
            tenant=tenant,
            detected_at__gte=timezone.now() - timedelta(days=90)
        ).count()
        
        if recent_breaches == 0:
            score += 20
        
        # Retention policies in place (20 points)
        retention_policies = DataRetentionPolicy.objects.filter(tenant=tenant).count()
        if retention_policies > 0:
            score += 20
        
        # PIAs completed (20 points)
        completed_pias = PrivacyImpactAssessment.objects.filter(
            tenant=tenant,
            status='approved'
        ).count()
        
        if completed_pias > 0:
            score += 20
        
        return min(score, max_score)


@require_http_methods(["GET"])
def data_subjects_list(request):
    """List all data subjects for a tenant"""
    tenant = getattr(request, 'tenant', None)
    if not tenant:
        return JsonResponse({'error': 'Tenant context required'}, status=400)
    
    subjects = DataSubject.objects.filter(tenant=tenant).values(
        'id', 'email', 'first_name', 'last_name', 
        'consent_status', 'consent_given_at', 'data_categories'
    )
    
    return JsonResponse({
        'data_subjects': list(subjects)
    })


@require_http_methods(["POST"])
@csrf_exempt
def data_subject_consent(request):
    """Record data subject consent"""
    try:
        data = json.loads(request.body)
        tenant = getattr(request, 'tenant', None)
        
        if not tenant:
            return JsonResponse({'error': 'Tenant context required'}, status=400)
        
        # Create or update data subject
        subject, created = DataSubject.objects.get_or_create(
            email=data['email'],
            tenant=tenant,
            defaults={
                'first_name': data.get('first_name', ''),
                'last_name': data.get('last_name', ''),
                'consent_status': 'given',
                'consent_given_at': timezone.now(),
                'consent_purpose': data.get('purpose', ''),
                'data_categories': data.get('data_categories', []),
                'processing_purposes': data.get('processing_purposes', [])
            }
        )
        
        if not created:
            # Update existing subject
            subject.consent_status = 'given'
            subject.consent_given_at = timezone.now()
            subject.consent_purpose = data.get('purpose', '')
            subject.data_categories = data.get('data_categories', [])
            subject.processing_purposes = data.get('processing_purposes', [])
            subject.save()
        
        # Create consent record
        ConsentRecord.objects.create(
            data_subject=subject,
            consent_type=data.get('consent_type', 'explicit'),
            purpose=data.get('purpose', ''),
            specific_consent=data.get('specific_consent', True),
            freely_given=data.get('freely_given', True),
            unambiguous=data.get('unambiguous', True),
            consent_method=data.get('consent_method', 'web_form'),
            consent_statement=data.get('consent_statement', ''),
            withdrawal_method=data.get('withdrawal_method', 'email'),
            given_at=timezone.now(),
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return JsonResponse({
            'status': 'success',
            'message': 'Consent recorded successfully',
            'data_subject_id': subject.id
        })
        
    except Exception as e:
        logger.error(f"Failed to record consent: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["POST"])
@csrf_exempt
def withdraw_consent(request):
    """Withdraw data subject consent"""
    try:
        data = json.loads(request.body)
        tenant = getattr(request, 'tenant', None)
        
        if not tenant:
            return JsonResponse({'error': 'Tenant context required'}, status=400)
        
        subject = DataSubject.objects.get(
            email=data['email'],
            tenant=tenant
        )
        
        subject.consent_status = 'withdrawn'
        subject.consent_withdrawn_at = timezone.now()
        subject.save()
        
        # Update consent records
        ConsentRecord.objects.filter(
            data_subject=subject,
            withdrawn_at__isnull=True
        ).update(withdrawn_at=timezone.now())
        
        return JsonResponse({
            'status': 'success',
            'message': 'Consent withdrawn successfully'
        })
        
    except DataSubject.DoesNotExist:
        return JsonResponse({'error': 'Data subject not found'}, status=404)
    except Exception as e:
        logger.error(f"Failed to withdraw consent: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["POST"])
@csrf_exempt
def data_subject_request(request):
    """Handle data subject rights requests"""
    try:
        data = json.loads(request.body)
        tenant = getattr(request, 'tenant', None)
        
        if not tenant:
            return JsonResponse({'error': 'Tenant context required'}, status=400)
        
        # Find or create data subject
        subject, created = DataSubject.objects.get_or_create(
            email=data['requester_email'],
            tenant=tenant,
            defaults={
                'first_name': data.get('requester_name', '').split()[0] if data.get('requester_name') else '',
                'last_name': ' '.join(data.get('requester_name', '').split()[1:]) if data.get('requester_name') else '',
                'consent_status': 'not_required'
            }
        )
        
        # Create request
        subject_request = DataSubjectRequest.objects.create(
            request_type=data['request_type'],
            description=data['description'],
            data_subject=subject,
            requester_email=data['requester_email'],
            requester_name=data.get('requester_name', ''),
            legal_basis=data.get('legal_basis', ''),
            verification_method=data.get('verification_method', 'email')
        )
        
        return JsonResponse({
            'status': 'success',
            'message': 'Request submitted successfully',
            'request_id': subject_request.id
        })
        
    except Exception as e:
        logger.error(f"Failed to create data subject request: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def data_breaches_list(request):
    """List data breaches for a tenant"""
    tenant = getattr(request, 'tenant', None)
    if not tenant:
        return JsonResponse({'error': 'Tenant context required'}, status=400)
    
    breaches = DataBreach.objects.filter(tenant=tenant).values(
        'id', 'description', 'breach_type', 'severity', 'status',
        'detected_at', 'contained_at', 'resolved_at'
    )
    
    return JsonResponse({
        'data_breaches': list(breaches)
    })


@require_http_methods(["POST"])
@csrf_exempt
def report_data_breach(request):
    """Report a data breach"""
    try:
        data = json.loads(request.body)
        tenant = getattr(request, 'tenant', None)
        user = request.user if hasattr(request, 'user') else None
        
        if not tenant:
            return JsonResponse({'error': 'Tenant context required'}, status=400)
        
        breach = DataBreach.objects.create(
            description=data['description'],
            breach_type=data.get('breach_type', ''),
            severity=data.get('severity', 'medium'),
            data_categories_affected=data.get('data_categories_affected', []),
            number_of_affected_subjects=data.get('number_of_affected_subjects'),
            potential_risks=data.get('potential_risks', ''),
            measures_taken=data.get('measures_taken', ''),
            detected_at=timezone.now(),
            tenant=tenant,
            reported_by=user
        )
        
        return JsonResponse({
            'status': 'success',
            'message': 'Data breach reported successfully',
            'breach_id': breach.id
        })
        
    except Exception as e:
        logger.error(f"Failed to report data breach: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def retention_policies_list(request):
    """List data retention policies"""
    tenant = getattr(request, 'tenant', None)
    if not tenant:
        return JsonResponse({'error': 'Tenant context required'}, status=400)
    
    policies = DataRetentionPolicy.objects.filter(tenant=tenant).values(
        'id', 'name', 'description', 'retention_type', 
        'retention_period_days', 'data_categories', 'legal_basis'
    )
    
    return JsonResponse({
        'retention_policies': list(policies)
    })


@require_http_methods(["GET"])
def privacy_impact_assessments_list(request):
    """List privacy impact assessments"""
    tenant = getattr(request, 'tenant', None)
    if not tenant:
        return JsonResponse({'error': 'Tenant context required'}, status=400)
    
    pias = PrivacyImpactAssessment.objects.filter(tenant=tenant).values(
        'id', 'title', 'status', 'risk_level', 'high_risk_processing',
        'created_at', 'approved_at'
    )
    
    return JsonResponse({
        'privacy_impact_assessments': list(pias)
    })
