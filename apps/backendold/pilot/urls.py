from django.urls import path
from . import views

urlpatterns = [
    # Pilot programs
    path('programs/', views.pilot_programs_list, name='pilot-programs-list'),
    path('programs/<int:program_id>/', views.pilot_program_detail, name='pilot-program-detail'),
    path('programs/<int:program_id>/participants/', views.pilot_participants_list, name='pilot-participants-list'),
    
    # Participants
    path('participants/<int:participant_id>/', views.pilot_participant_detail, name='pilot-participant-detail'),
    path('participants/<int:participant_id>/feedback/', views.pilot_feedback_list, name='pilot-feedback-list'),
    path('participants/<int:participant_id>/feedback/submit/', views.submit_pilot_feedback, name='submit-pilot-feedback'),
    
    # Case studies
    path('case-studies/', views.case_studies_list, name='case-studies-list'),
    path('case-studies/<int:case_study_id>/', views.case_study_detail, name='case-study-detail'),
    path('case-studies/<int:case_study_id>/approve/', views.approve_case_study, name='approve-case-study'),
    
    # Metrics
    path('metrics/', views.pilot_metrics_list, name='pilot-metrics-list'),
    path('metrics/<int:participant_id>/', views.participant_metrics, name='participant-metrics'),
    
    # Onboarding
    path('onboarding/<int:participant_id>/', views.pilot_onboarding, name='pilot-onboarding'),
    path('onboarding/<int:participant_id>/step/<int:step_id>/complete/', views.complete_onboarding_step, name='complete-onboarding-step'),
    
    # Success stories
    path('success-stories/', views.success_stories_list, name='success-stories-list'),
    path('success-stories/<int:story_id>/', views.success_story_detail, name='success-story-detail'),
]
