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
from .models import HelpArticle, HelpTooltip, DemoData, Language, Translation, UserPreference
import json


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def help_articles_list(request):
    """Get list of help articles"""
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
@permission_classes([IsAuthenticated])
def help_article_detail(request, slug):
    """Get help article detail"""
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
@permission_classes([IsAuthenticated])
def help_articles_search(request):
    """Search help articles"""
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
@permission_classes([IsAuthenticated])
def tooltips_list(request):
    """Get list of tooltips"""
    tooltips = HelpTooltip.objects.filter(is_active=True)
    data = []
    for tooltip in tooltips:
        data.append({
            'id': tooltip.id,
            'element_id': tooltip.element_id,
            'title': tooltip.title,
            'content': tooltip.content,
            'trigger_type': tooltip.trigger_type,
            'position': tooltip.position,
            'placement': tooltip.placement,
            'show_delay': tooltip.show_delay,
            'hide_delay': tooltip.hide_delay,
            'max_width': tooltip.max_width,
            'page_url': tooltip.page_url,
        })
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def tooltip_detail(request, element_id):
    """Get tooltip detail"""
    tooltip = get_object_or_404(HelpTooltip, element_id=element_id, is_active=True)
    data = {
        'id': tooltip.id,
        'element_id': tooltip.element_id,
        'title': tooltip.title,
        'content': tooltip.content,
        'trigger_type': tooltip.trigger_type,
        'position': tooltip.position,
        'placement': tooltip.placement,
        'show_delay': tooltip.show_delay,
        'hide_delay': tooltip.hide_delay,
        'max_width': tooltip.max_width,
        'page_url': tooltip.page_url,
    }
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def demo_data_list(request):
    """Get list of demo data"""
    demo_data = DemoData.objects.filter(is_active=True)
    data = []
    for item in demo_data:
        data.append({
            'id': item.id,
            'name': item.name,
            'description': item.description,
            'data_type': item.data_type,
            'created_at': item.created_at,
            'updated_at': item.updated_at,
        })
    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def load_demo_data(request, data_id):
    """Load demo data"""
    demo_data = get_object_or_404(DemoData, id=data_id, is_active=True)
    
    # Here you would implement the actual demo data loading logic
    # For now, just return success
    return Response({
        'message': f'Demo data "{demo_data.name}" loaded successfully',
        'data_type': demo_data.data_type,
        'record_count': len(demo_data.data_json) if isinstance(demo_data.data_json, list) else 1
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reset_demo_data(request):
    """Reset all demo data"""
    # Here you would implement the actual demo data reset logic
    return Response({
        'message': 'All demo data has been reset successfully'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def languages_list(request):
    """Get list of supported languages"""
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


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def translations_list(request):
    """Get list of translations"""
    language_code = request.GET.get('language', 'en')
    language = get_object_or_404(Language, code=language_code, is_active=True)
    
    translations = Translation.objects.filter(language=language)
    data = {}
    for translation in translations:
        data[translation.key] = translation.text
    
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def translation_detail(request, key):
    """Get specific translation"""
    language_code = request.GET.get('language', 'en')
    language = get_object_or_404(Language, code=language_code, is_active=True)
    
    translation = get_object_or_404(Translation, key=key, language=language)
    data = {
        'key': translation.key,
        'text': translation.text,
        'context': translation.context,
        'language': language.code,
    }
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_preferences(request):
    """Get user preferences"""
    preferences, created = UserPreference.objects.get_or_create(user=request.user)
    
    data = {
        'language': preferences.language.code if preferences.language else 'en',
        'show_tooltips': preferences.show_tooltips,
        'show_demo_mode': preferences.show_demo_mode,
        'help_level': preferences.help_level,
        'theme': preferences.theme,
    }
    return Response(data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_preferences(request):
    """Update user preferences"""
    preferences, created = UserPreference.objects.get_or_create(user=request.user)
    
    # Update language
    if 'language' in request.data:
        language_code = request.data['language']
        try:
            language = Language.objects.get(code=language_code, is_active=True)
            preferences.language = language
        except Language.DoesNotExist:
            return Response({'error': 'Invalid language code'}, status=status.HTTP_400_BAD_REQUEST)
    
    # Update other preferences
    if 'show_tooltips' in request.data:
        preferences.show_tooltips = request.data['show_tooltips']
    if 'show_demo_mode' in request.data:
        preferences.show_demo_mode = request.data['show_demo_mode']
    if 'help_level' in request.data:
        preferences.help_level = request.data['help_level']
    if 'theme' in request.data:
        preferences.theme = request.data['theme']
    
    preferences.save()
    
    return Response({
        'message': 'Preferences updated successfully',
        'preferences': {
            'language': preferences.language.code if preferences.language else 'en',
            'show_tooltips': preferences.show_tooltips,
            'show_demo_mode': preferences.show_demo_mode,
            'help_level': preferences.help_level,
            'theme': preferences.theme,
        }
    })
