"""
Public Tenant API URLs

This module defines tenant-specific APIs that should be accessible
without authentication for public consumption (like help articles, pricing, etc.)
"""

from django.urls import path, include
from . import public_tenant_views

# Public tenant API URL patterns (no authentication required)
urlpatterns = [
    # Public help system (no auth required)
    path('help/', include([
        path('articles/', public_tenant_views.public_help_articles_list, name='public-help-articles'),
        path('articles/<slug:slug>/', public_tenant_views.public_help_article_detail, name='public-help-article-detail'),
        path('articles/search/', public_tenant_views.public_help_articles_search, name='public-help-articles-search'),
        path('faqs/', public_tenant_views.public_faqs_list, name='public-faqs'),
        path('languages/', public_tenant_views.public_languages_list, name='public-languages'),
    ])),
    
    # Public support system (no auth required)
    path('support/', include([
        path('faqs/', public_tenant_views.public_support_faqs, name='public-support-faqs'),
        path('knowledge-base/', public_tenant_views.public_knowledge_base, name='public-knowledge-base'),
        path('contact/', public_tenant_views.public_contact_form, name='public-contact-form'),
    ])),
    
    # Public pilot program info (no auth required)
    path('pilot/', include([
        path('info/', public_tenant_views.public_pilot_info, name='public-pilot-info'),
        path('case-studies/', public_tenant_views.public_case_studies, name='public-case-studies'),
        path('success-stories/', public_tenant_views.public_success_stories, name='public-success-stories'),
    ])),
    
    # Public monitoring/status (no auth required)
    path('status/', include([
        path('health/', public_tenant_views.public_health_check, name='public-health-check'),
        path('metrics/', public_tenant_views.public_metrics, name='public-metrics'),
    ])),
]
