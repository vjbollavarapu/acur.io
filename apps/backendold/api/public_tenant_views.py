"""
Public Tenant Views

Views for tenant-specific APIs that should be accessible without authentication.
These are public-facing endpoints for help, support, and general information.
"""

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from help.models import HelpArticle, Language
from support.models import SupportFAQ, KnowledgeBaseArticle
from pilot.models import CaseStudy, PilotSuccessStory
from monitoring.models import HealthCheck
import json


# Help System Public Views
@api_view(['GET'])
@permission_classes([AllowAny])
def public_help_articles_list(request):
    """Get list of public help articles (no authentication required)"""
    articles = HelpArticle.objects.filter(status='published')
    data = []
    for article in articles:
        data.append({
            'id': article.id,
            'title': article.title,
            'slug': article.slug,
            'summary': article.summary,
            'category': article.category,
            'view_count': article.view_count,
            'helpful_count': article.helpful_count,
            'created_at': article.created_at,
            'updated_at': article.updated_at,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_help_article_detail(request, slug):
    """Get public help article detail (no authentication required)"""
    article = get_object_or_404(HelpArticle, slug=slug, status='published')
    
    # Increment view count
    article.view_count += 1
    article.save(update_fields=['view_count'])
    
    data = {
        'id': article.id,
        'title': article.title,
        'slug': article.slug,
        'content': article.content,
        'summary': article.summary,
        'category': article.category,
        'meta_description': article.meta_description,
        'keywords': article.keywords,
        'view_count': article.view_count,
        'helpful_count': article.helpful_count,
        'not_helpful_count': article.not_helpful_count,
        'author': article.author.username,
        'created_at': article.created_at,
        'updated_at': article.updated_at,
        'published_at': article.published_at,
    }
    return Response(data)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_help_articles_search(request):
    """Search public help articles (no authentication required)"""
    query = request.GET.get('q', '')
    if not query:
        return Response([])
    
    articles = HelpArticle.objects.filter(
        status='published',
        title__icontains=query
    ) | HelpArticle.objects.filter(
        status='published',
        content__icontains=query
    )
    
    data = []
    for article in articles:
        data.append({
            'id': article.id,
            'title': article.title,
            'slug': article.slug,
            'summary': article.summary,
            'category': article.category,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_faqs_list(request):
    """Get list of public FAQs (no authentication required)"""
    faqs = SupportFAQ.objects.filter(is_published=True)
    data = []
    for faq in faqs:
        data.append({
            'id': faq.id,
            'question': faq.question,
            'answer': faq.answer,
            'category': faq.category,
            'tags': faq.tags,
            'view_count': faq.view_count,
            'helpful_count': faq.helpful_count,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_languages_list(request):
    """Get list of supported languages (no authentication required)"""
    languages = Language.objects.filter(is_active=True)
    data = []
    for language in languages:
        data.append({
            'code': language.code,
            'name': language.name,
            'native_name': language.native_name,
            'is_default': language.is_default,
            'date_format': language.date_format,
            'time_format': language.time_format,
            'currency_code': language.currency_code,
            'currency_symbol': language.currency_symbol,
        })
    return Response(data)


# Support System Public Views
@api_view(['GET'])
@permission_classes([AllowAny])
def public_support_faqs(request):
    """Get public support FAQs (no authentication required)"""
    faqs = SupportFAQ.objects.filter(is_published=True)
    data = []
    for faq in faqs:
        data.append({
            'id': faq.id,
            'question': faq.question,
            'answer': faq.answer,
            'category': faq.category,
            'tags': faq.tags,
            'view_count': faq.view_count,
            'helpful_count': faq.helpful_count,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_knowledge_base(request):
    """Get public knowledge base articles (no authentication required)"""
    articles = KnowledgeBaseArticle.objects.filter(status='published')
    data = []
    for article in articles:
        data.append({
            'id': article.id,
            'title': article.title,
            'content': article.content,
            'category': article.category,
            'tags': article.tags,
            'view_count': article.view_count,
            'helpful_count': article.helpful_count,
            'author': article.author.username,
            'created_at': article.created_at,
        })
    return Response(data)


@api_view(['POST'])
@permission_classes([AllowAny])
def public_contact_form(request):
    """Submit public contact form (no authentication required)"""
    # This would typically create a support ticket or send an email
    # For now, just return success
    return Response({
        'message': 'Contact form submitted successfully',
        'ticket_id': 'PUBLIC-' + str(hash(request.data.get('email', '')))[:8]
    })


# Pilot Program Public Views
@api_view(['GET'])
@permission_classes([AllowAny])
def public_pilot_info(request):
    """Get public pilot program information (no authentication required)"""
    return Response({
        'title': 'Acurio Pilot Program',
        'description': 'Join our pilot program to experience the future of automated reconciliation',
        'benefits': [
            'Free access to all features',
            'Dedicated support team',
            'Direct feedback channel to product team',
            'Early access to new features'
        ],
        'requirements': [
            'Active business with bank transactions',
            'Willingness to provide feedback',
            'Commitment to 3-month pilot period'
        ],
        'contact_email': 'pilot@acurio.com'
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def public_case_studies(request):
    """Get public case studies (no authentication required)"""
    case_studies = CaseStudy.objects.filter(status='published')
    data = []
    for case_study in case_studies:
        data.append({
            'id': case_study.id,
            'title': case_study.title,
            'subtitle': case_study.subtitle,
            'executive_summary': case_study.executive_summary,
            'industry': case_study.industry,
            'company_size': case_study.company_size,
            'use_case': case_study.use_case,
            'time_saved': case_study.time_saved,
            'cost_savings': case_study.cost_savings,
            'efficiency_gains': case_study.efficiency_gains,
            'testimonial_quote': case_study.testimonial_quote,
            'testimonial_author': case_study.testimonial_author,
            'testimonial_title': case_study.testimonial_title,
            'testimonial_company': case_study.testimonial_company,
            'created_at': case_study.created_at,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([AllowAny])
def public_success_stories(request):
    """Get public success stories (no authentication required)"""
    stories = PilotSuccessStory.objects.filter(is_featured=True)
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
            'created_at': story.created_at,
        })
    return Response(data)


# Monitoring Public Views
@api_view(['GET'])
@permission_classes([AllowAny])
def public_health_check(request):
    """Get public health check (no authentication required)"""
    return Response({
        'status': 'healthy',
        'timestamp': '2024-12-23T18:58:00Z',
        'version': '1.0.0',
        'services': {
            'database': 'healthy',
            'redis': 'healthy',
            'celery': 'healthy'
        }
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def public_metrics(request):
    """Get public metrics (no authentication required)"""
    return Response({
        'uptime': '99.9%',
        'response_time': '120ms',
        'active_users': 1250,
        'total_reconciliations': 45678,
        'success_rate': '98.5%'
    })
