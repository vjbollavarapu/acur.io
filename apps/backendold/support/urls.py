from django.urls import path
from . import views

urlpatterns = [
    # Support dashboard
    path('dashboard/', views.SupportDashboardView.as_view(), name='support-dashboard'),
    
    # Tickets
    path('tickets/', views.tickets_list, name='tickets-list'),
    path('tickets/create/', views.create_ticket, name='create-ticket'),
    path('tickets/<int:ticket_id>/', views.ticket_detail, name='ticket-detail'),
    path('tickets/<int:ticket_id>/comments/', views.add_comment, name='add-comment'),
    
    # Knowledge Base
    path('knowledge-base/search/', views.knowledge_base_search, name='kb-search'),
    path('faqs/', views.faq_list, name='faq-list'),
    
    # Surveys
    path('surveys/submit/', views.submit_survey, name='submit-survey'),
    
    # Analytics
    path('analytics/', views.support_analytics, name='support-analytics'),
]
