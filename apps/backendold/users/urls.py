from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views, auth_views

urlpatterns = [
    # JWT Authentication
    path('auth/login/', auth_views.CustomTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', auth_views.CustomTokenRefreshView.as_view(), name='token_refresh'),
    path('auth/logout/', auth_views.logout_view, name='logout'),
    path('auth/register/', auth_views.register_view, name='register'),
    
    # Password Reset
    path('auth/password-reset/', auth_views.password_reset_request, name='password_reset_request'),
    path('auth/password-reset-confirm/', auth_views.password_reset_confirm, name='password_reset_confirm'),
    
    # MFA
    path('auth/mfa-setup/', auth_views.mfa_setup, name='mfa_setup'),
    path('auth/mfa-verify/', auth_views.mfa_verify, name='mfa_verify'),
    path('auth/mfa-disable/', auth_views.mfa_disable, name='mfa_disable'),
    
    # User Profile
    path('auth/profile/', auth_views.user_profile, name='user_profile'),
    path('auth/profile/update/', auth_views.update_profile, name='update_profile'),
    
    # Legacy endpoints (for backward compatibility)
    path('register/', views.UserRegistrationView.as_view(), name='user-register'),
    path('login/', views.UserLoginView.as_view(), name='user-login'),
    path('logout/', views.logout, name='user-logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    
    # User profile
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('update/', views.UserUpdateView.as_view(), name='user-update'),
    path('change-password/', views.PasswordChangeView.as_view(), name='password-change'),
    path('verify-email/', views.verify_email, name='verify-email'),
    
    # User sessions
    path('sessions/', views.UserSessionsView.as_view(), name='user-sessions'),
    
    # Roles
    path('roles/', views.RoleListView.as_view(), name='role-list'),
    
    # Dashboard and stats
    path('dashboard/', views.user_dashboard, name='user-dashboard'),
    path('stats/', views.user_stats, name='user-stats'),
]
