from django.urls import path
from . import views, import_views, ai_views

urlpatterns = [
    # Transaction import
    path('import/', import_views.import_transactions, name='import-transactions'),
    path('import/<uuid:import_id>/status/', import_views.get_import_status, name='import-status'),
    path('import/<uuid:import_id>/errors/', import_views.get_import_errors, name='import-errors'),
    path('imports/', import_views.list_imports, name='list-imports'),
    
    # AI reconciliation
    path('ai/start/', ai_views.start_reconciliation_job, name='start-reconciliation-job'),
    path('ai/jobs/<uuid:job_id>/status/', ai_views.get_reconciliation_job_status, name='reconciliation-job-status'),
    path('ai/jobs/', ai_views.list_reconciliation_jobs, name='list-reconciliation-jobs'),
    path('ai/jobs/<uuid:job_id>/results/', ai_views.get_reconciliation_results, name='reconciliation-results'),
    path('ai/flag-anomalies/', ai_views.flag_anomalies_endpoint, name='flag-anomalies'),
    path('ai/flagged/', ai_views.get_flagged_transactions, name='flagged-transactions'),
    path('ai/reports/', ai_views.generate_reconciliation_report, name='generate-reconciliation-report'),
    
    # Legacy reconciliation jobs
    path('jobs/', views.ReconciliationJobListView.as_view(), name='reconciliation-job-list'),
    path('jobs/<uuid:pk>/', views.ReconciliationJobDetailView.as_view(), name='reconciliation-job-detail'),
    path('jobs/<uuid:job_id>/results/', views.ReconciliationResultListView.as_view(), name='reconciliation-result-list'),
    path('jobs/<uuid:job_id>/results/<uuid:pk>/', views.ReconciliationResultDetailView.as_view(), name='reconciliation-result-detail'),
    
    # Rules and models
    path('rules/', views.ReconciliationRuleListView.as_view(), name='reconciliation-rule-list'),
    path('rules/<uuid:pk>/', views.ReconciliationRuleDetailView.as_view(), name='reconciliation-rule-detail'),
    path('ai-models/', views.AIModelListView.as_view(), name='ai-model-list'),
    path('ai-models/<uuid:pk>/', views.AIModelDetailView.as_view(), name='ai-model-detail'),
    
    # AI Matching endpoints
    path('ai-matching/<uuid:job_id>/run/', views.run_ai_matching, name='run-ai-matching'),
    path('ai-matching/<uuid:job_id>/matches/', views.get_ai_matches, name='get-ai-matches'),
    path('ai-matching/<uuid:job_id>/explanations/', views.get_ai_explanations, name='get-ai-explanations'),
    path('ai-matching/<uuid:job_id>/unmatched/', views.get_unmatched_transactions, name='get-unmatched-transactions'),
    path('ai-matching/<uuid:job_id>/versions/', views.get_reconciliation_versions, name='get-reconciliation-versions'),
    
    # Manual override endpoints
    path('matches/<uuid:match_id>/accept/', views.accept_match, name='accept-match'),
    path('matches/<uuid:match_id>/reject/', views.reject_match, name='reject-match'),
    path('matches/manual/', views.create_match, name='create-manual-match'),
    path('explanations/<uuid:explanation_id>/resolve/', views.resolve_explanation_view, name='resolve-explanation'),
    path('matches/batch-accept/', views.batch_accept, name='batch-accept-matches'),
    path('matches/batch-reject/', views.batch_reject, name='batch-reject-matches'),
    path('transactions/<uuid:transaction_id>/suggestions/', views.get_suggestions, name='get-match-suggestions'),
    
    # Report generation
    path('reports/<uuid:job_id>/generate/', views.generate_reconciliation_report, name='generate-reconciliation-report'),
    
    # Statistics
    path('stats/', views.reconciliation_stats, name='reconciliation-stats'),
]
