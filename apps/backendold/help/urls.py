from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, secure_views

# Create router for secure ViewSets
router = DefaultRouter()
router.register(r'articles', secure_views.HelpArticleViewSet, basename='help-articles')
router.register(r'tooltips', secure_views.HelpTooltipViewSet, basename='help-tooltips')
router.register(r'demo-data', secure_views.DemoDataViewSet, basename='demo-data')
router.register(r'languages', secure_views.LanguageViewSet, basename='languages')
router.register(r'translations', secure_views.TranslationViewSet, basename='translations')
router.register(r'preferences', secure_views.UserPreferenceViewSet, basename='user-preferences')

urlpatterns = [
    # Include secure ViewSets
    path('', include(router.urls)),
    
    # Legacy function-based views (for backward compatibility)
    path('legacy/articles/', views.help_articles_list, name='help-articles-list-legacy'),
    path('legacy/articles/<slug:slug>/', views.help_article_detail, name='help-article-detail-legacy'),
    path('legacy/articles/search/', views.help_articles_search, name='help-articles-search-legacy'),
    
    # Legacy tooltips
    path('legacy/tooltips/', views.tooltips_list, name='tooltips-list-legacy'),
    path('legacy/tooltips/<str:element_id>/', views.tooltip_detail, name='tooltip-detail-legacy'),
    
    # Legacy demo data
    path('legacy/demo-data/', views.demo_data_list, name='demo-data-list-legacy'),
    path('legacy/demo-data/<int:data_id>/load/', views.load_demo_data, name='load-demo-data-legacy'),
    path('legacy/demo-data/reset/', views.reset_demo_data, name='reset-demo-data-legacy'),
    
    # Legacy languages and translations
    path('legacy/languages/', views.languages_list, name='languages-list-legacy'),
    path('legacy/translations/', views.translations_list, name='translations-list-legacy'),
    path('legacy/translations/<str:key>/', views.translation_detail, name='translation-detail-legacy'),
    
    # Legacy user preferences
    path('legacy/preferences/', views.user_preferences, name='user-preferences-legacy'),
    path('legacy/preferences/update/', views.update_preferences, name='update-preferences-legacy'),
]
