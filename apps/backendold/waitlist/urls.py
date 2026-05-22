from django.urls import path
from . import views

urlpatterns = [
    # Public waitlist endpoints
    path('join/', views.WaitlistEntryCreateView.as_view(), name='waitlist-join'),
    path('stats/', views.waitlist_stats, name='waitlist-stats'),
    path('check/', views.check_waitlist_status, name='waitlist-check'),
    
    # Admin endpoints
    path('entries/', views.WaitlistEntryListView.as_view(), name='waitlist-entries'),
]
