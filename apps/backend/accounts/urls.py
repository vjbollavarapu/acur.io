"""
Accounts URL patterns for the prjdjango project.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import UserViewSet, TenantViewSet, MembershipViewSet, custom_login, TenantInviteUserView, AcceptInvitationView, InvitationListView, InvitationRevokeView, ValidateInvitationView, WhoamiView

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'tenants', TenantViewSet)
router.register(r'memberships', MembershipViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    # Authentication endpoints
    path('auth/login/', custom_login, name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    
    # Tenant invitation endpoints
    path('invite/', TenantInviteUserView.as_view(), name='tenant_invite'),
    path('accept-invite/', AcceptInvitationView.as_view(), name='accept_invite'),
    path('validate-invite/', ValidateInvitationView.as_view(), name='validate_invite'),
    path('invites/', InvitationListView.as_view(), name='invitation_list'),
    path('invites/<uuid:invitation_id>/', InvitationRevokeView.as_view(), name='invitation_revoke'),
    path('whoami/', WhoamiView.as_view(), name='whoami'),
]
