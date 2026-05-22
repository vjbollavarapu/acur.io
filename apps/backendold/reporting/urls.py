from django.urls import path
from . import views

app_name = 'reporting'

urlpatterns = [
    # Report Templates
    path('templates/', views.ReportTemplateListView.as_view(), name='template-list'),
    path('templates/<int:pk>/', views.ReportTemplateDetailView.as_view(), name='template-detail'),
    
    # Scheduled Reports
    path('scheduled/', views.ScheduledReportListView.as_view(), name='scheduled-list'),
    path('scheduled/<int:pk>/', views.ScheduledReportDetailView.as_view(), name='scheduled-detail'),
    
    # Generated Reports
    path('generated/', views.GeneratedReportListView.as_view(), name='generated-list'),
    path('generated/<int:pk>/', views.GeneratedReportDetailView.as_view(), name='generated-detail'),
    
    # Report Exports
    path('exports/', views.ReportExportListView.as_view(), name='export-list'),
    path('exports/<int:export_id>/download/', views.download_export, name='download-export'),
    
    # Report Operations
    path('generate/', views.generate_report, name='generate-report'),
    path('export/', views.export_report, name='export-report'),
    
    # AI Insights
    path('generated/<int:report_id>/ai-insights/', views.ai_insights, name='ai-insights'),
    
    # Subscriptions
    path('scheduled/<int:scheduled_report_id>/subscribe/', views.subscribe_to_report, name='subscribe-report'),
    path('scheduled/<int:scheduled_report_id>/unsubscribe/', views.unsubscribe_from_report, name='unsubscribe-report'),
    path('subscriptions/', views.my_subscriptions, name='my-subscriptions'),
    
    # Dashboard and Stats
    path('dashboard-stats/', views.dashboard_stats, name='dashboard-stats'),
    
    # Admin Tasks
    path('admin/process-scheduled/', views.process_scheduled_reports_task, name='process-scheduled-reports'),
]