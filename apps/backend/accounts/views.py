"""
Accounts API views for user and tenant management.

Provides ViewSets for User, Tenant, and Membership with tenant filtering.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.utils import timezone
from datetime import timedelta
import uuid
from core.views import TenantFilteredViewSet
from .models import User, Tenant, Membership, UserProfile, Invitation
from .utils import generate_invite_token, get_invitation_expiry
from .serializers import (
    UserSerializer, TenantSerializer, MembershipSerializer, 
    UserProfileSerializer, UserRegistrationSerializer,
    TenantRegistrationSerializer, MembershipInviteSerializer,
    LoginSerializer
)


class UserViewSet(TenantFilteredViewSet):
    """
    ViewSet for user management.
    """
    
    queryset = User.objects.all()
    serializer_class = UserSerializer
    search_fields = ['username', 'email', 'first_name', 'last_name']
    filterset_fields = ['is_active', 'is_verified']
    ordering_fields = ['username', 'email', 'date_joined', 'last_login']
    ordering = ['username']
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        """Register a new user."""
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh)
                }
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def profile(self, request, pk=None):
        """Get user profile."""
        user = self.get_object()
        profile, created = UserProfile.objects.get_or_create(user=user)
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)
    
    @action(detail=True, methods=['put', 'patch'])
    def update_profile(self, request, pk=None):
        """Update user profile."""
        user = self.get_object()
        profile, created = UserProfile.objects.get_or_create(user=user)
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user information."""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def tenants(self, request):
        """Get user's tenants."""
        user_tenants = request.user.get_tenants()
        serializer = TenantSerializer(user_tenants, many=True)
        return Response(serializer.data)


class TenantViewSet(TenantFilteredViewSet):
    """
    ViewSet for tenant management.
    """
    
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    search_fields = ['name', 'description', 'email']
    filterset_fields = ['is_active', 'is_trial', 'subscription_plan']
    ordering_fields = ['name', 'created_at']
    ordering = ['name']
    
    @action(detail=False, methods=['post'], permission_classes=[AllowAny])
    def register(self, request):
        """Register a new tenant."""
        serializer = TenantRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            tenant = serializer.save()
            # Create admin membership for the creator
            if request.user.is_authenticated:
                Membership.objects.create(
                    user=request.user,
                    tenant=tenant,
                    role='admin',
                    is_active=True,
                    is_primary=True
                )
            return Response(TenantSerializer(tenant).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def members(self, request, pk=None):
        """Get tenant members."""
        tenant = self.get_object()
        members = tenant.get_members()
        serializer = UserSerializer(members, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def invite_member(self, request, pk=None):
        """Invite a new member to the tenant."""
        tenant = self.get_object()
        serializer = MembershipInviteSerializer(data=request.data)
        if serializer.is_valid():
            # Add invitation logic here
            return Response({'message': 'Invitation sent'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def stats(self, request, pk=None):
        """Get tenant statistics."""
        tenant = self.get_object()
        stats = {
            'total_members': tenant.get_members().count(),
            'admin_members': tenant.get_admins().count(),
            'is_trial': tenant.is_trial,
            'subscription_plan': tenant.subscription_plan,
            'max_users': tenant.max_users
        }
        return Response(stats)


class MembershipViewSet(TenantFilteredViewSet):
    """
    ViewSet for membership management.
    """
    
    queryset = Membership.objects.all()
    serializer_class = MembershipSerializer
    search_fields = ['user__username', 'user__email', 'role']
    filterset_fields = ['role', 'is_active', 'is_primary']
    ordering_fields = ['role', 'created_at', 'last_accessed']
    ordering = ['-created_at']
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a membership."""
        membership = self.get_object()
        membership.is_active = True
        membership.save(update_fields=['is_active'])
        serializer = self.get_serializer(membership)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate a membership."""
        membership = self.get_object()
        membership.is_active = False
        membership.save(update_fields=['is_active'])
        serializer = self.get_serializer(membership)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def change_role(self, request, pk=None):
        """Change membership role."""
        membership = self.get_object()
        new_role = request.data.get('role')
        if new_role in [choice[0] for choice in Membership.ROLE_CHOICES]:
            membership.role = new_role
            membership.save(update_fields=['role'])
            serializer = self.get_serializer(membership)
            return Response(serializer.data)
        return Response({'error': 'Invalid role'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def grant_permission(self, request, pk=None):
        """Grant a permission to a membership."""
        membership = self.get_object()
        permission = request.data.get('permission')
        if permission:
            membership.grant_permission(permission)
            serializer = self.get_serializer(membership)
            return Response(serializer.data)
        return Response({'error': 'Permission required'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def revoke_permission(self, request, pk=None):
        """Revoke a permission from a membership."""
        membership = self.get_object()
        permission = request.data.get('permission')
        if permission:
            membership.revoke_permission(permission)
            serializer = self.get_serializer(membership)
            return Response(serializer.data)
        return Response({'error': 'Permission required'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def custom_login(request):
    """
    Custom login view that accepts either email or username.
    """
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        refresh = RefreshToken.for_user(user)
        
        # Get user's primary tenant (handle case where user has no memberships)
        try:
            primary_membership = user.memberships.filter(is_primary=True).first()
            tenant_id = primary_membership.tenant.id if primary_membership else None
        except AttributeError:
            # User has no memberships yet
            tenant_id = None
        
        return Response({
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'tenant_id': str(tenant_id) if tenant_id else None
            }
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TenantInviteUserView(APIView):
    """
    API view for inviting users to join a tenant.
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Invite a user to join the current tenant.
        
        Payload:
        {
            "email": "user@example.com",
            "role": "user"  # or "admin", "viewer", "guest"
        }
        """
        # 1. Verify requester has permission (is tenant admin or manager)
        try:
            # Get the current user's membership in the current tenant
            tenant_id = getattr(request, 'tenant_id', None)
            
            # If no tenant context, try to get user's primary tenant
            if not tenant_id:
                try:
                    primary_membership = Membership.objects.filter(
                        user=request.user,
                        is_active=True,
                        is_primary=True
                    ).first()
                    
                    if not primary_membership:
                        # Get any active membership
                        primary_membership = Membership.objects.filter(
                            user=request.user,
                            is_active=True
                        ).first()
                    
                    if not primary_membership:
                        return Response({
                            'error': 'No tenant membership found. Please ensure you are a member of a tenant.'
                        }, status=status.HTTP_400_BAD_REQUEST)
                    
                    current_tenant = primary_membership.tenant
                    user_membership = primary_membership
                except Exception as e:
                    return Response({
                        'error': f'Error finding tenant membership: {str(e)}'
                    }, status=status.HTTP_400_BAD_REQUEST)
            else:
                from .models import Tenant
                current_tenant = Tenant.objects.get(id=tenant_id)
                user_membership = Membership.objects.get(
                    user=request.user,
                    tenant=current_tenant,
                    is_active=True
                )
            
            # Check if user has permission to invite (admin or manager role)
            if user_membership.role not in ['admin']:
                return Response({
                    'error': 'Insufficient permissions. Only tenant administrators can invite users.'
                }, status=status.HTTP_403_FORBIDDEN)
                
        except Membership.DoesNotExist:
            return Response({
                'error': 'You are not a member of this tenant.'
            }, status=status.HTTP_403_FORBIDDEN)
        
        # 2. Accept payload: {"email": "user@example.com", "role": "ACCOUNTANT"}
        email = request.data.get('email')
        role = request.data.get('role', 'user')
        
        if not email:
            return Response({
                'error': 'Email is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate role
        valid_roles = [choice[0] for choice in Membership.ROLE_CHOICES]
        if role not in valid_roles:
            return Response({
                'error': f'Invalid role. Must be one of: {", ".join(valid_roles)}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if user is already a member of this tenant
        try:
            existing_user = User.objects.get(email=email)
            existing_membership = Membership.objects.filter(
                user=existing_user,
                tenant=current_tenant
            ).first()
            
            if existing_membership and existing_membership.is_active:
                return Response({
                    'error': 'User is already a member of this tenant'
                }, status=status.HTTP_400_BAD_REQUEST)
                
        except User.DoesNotExist:
            existing_user = None
        
        # 3. If user exists: create Membership(tenant=request.tenant, user=user, is_active=False)
        # 4. If user doesn't exist: create User (inactive) and create Membership(is_active=False)
        if existing_user:
            # User exists, create inactive membership
            membership, created = Membership.objects.get_or_create(
                user=existing_user,
                tenant=current_tenant,
                defaults={
                    'role': role,
                    'is_active': False,
                    'invited_by': request.user
                }
            )
        else:
            # User doesn't exist, create inactive user and membership
            user = User.objects.create_user(
                username=email.split('@')[0],  # Use email prefix as username
                email=email,
                password=User.objects.make_random_password(),  # Random password
                is_active=False,  # Inactive until they accept invitation
                is_verified=False
            )
            
            membership = Membership.objects.create(
                user=user,
                tenant=current_tenant,
                role=role,
                is_active=False,
                invited_by=request.user
            )
        
        # 5. Generate token (UUID) and save to Invitation model
        token = generate_invite_token()
        expires_at = get_invitation_expiry()
        
        invitation = Invitation.objects.create(
            email=email,
            tenant=current_tenant,
            token=token,
            expires_at=expires_at,
            role=role,
            invited_by=request.user,
            user=existing_user if existing_user else None
        )
        
        # 6. Send email (Celery) with link: https://app.acurio.ai/join?token=<token>
        from core.tasks import send_invitation_email
        
        # Queue the email task
        send_invitation_email.delay(
            email=email,
            token=token,
            tenant_name=current_tenant.name
        )
        
        invite_link = f"https://app.acurio.ai/join?token={token}"
        
        # 7. Return 201 with {"message": "Invitation sent"}
        return Response({
            'message': 'Invitation sent successfully',
            'invite_link': invite_link,  # For testing purposes
            'expires_at': expires_at.isoformat(),
            'invitation_id': str(invitation.id)
        }, status=status.HTTP_201_CREATED)


class AcceptInvitationView(APIView):
    """
    API view for accepting tenant invitations.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        Accept a tenant invitation.
        
        Payload:
        {
            "token": "invitation-token",
            "password": "user-password"  # Required if user doesn't exist
        }
        """
        # 1. Get token from payload
        token = request.data.get('token')
        password = request.data.get('password')
        
        if not token:
            return Response({
                'error': 'Invitation token is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 2. Validate Invitation not expired or accepted
        try:
            invitation = Invitation.objects.get(token=token)
        except Invitation.DoesNotExist:
            return Response({
                'error': 'Invalid invitation token'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if invitation.accepted:
            return Response({
                'error': 'Invitation has already been accepted'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if invitation.is_expired():
            return Response({
                'error': 'Invitation has expired'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # 3. If user exists → activate membership
        # 4. If not, create User with email/password, then link membership
        user = None
        
        try:
            # Try to find existing user
            user = User.objects.get(email=invitation.email)
            
            # User exists, just activate membership (no password needed)
            success, message = invitation.accept(user)
            if not success:
                return Response({
                    'error': message
                }, status=status.HTTP_400_BAD_REQUEST)
                    
        except User.DoesNotExist:
            # User doesn't exist, need password to create account
            if not password:
                return Response({
                    'error': 'Password is required to create a new account'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Create new user
            username = invitation.email.split('@')[0]
            user = User.objects.create_user(
                username=username,
                email=invitation.email,
                password=password,
                is_active=True,  # Activate user immediately
                is_verified=True
            )
            
            # Accept invitation with new user
            success, message = invitation.accept(user)
            if not success:
                return Response({
                    'error': message
                }, status=status.HTTP_400_BAD_REQUEST)
        
        # 5. Mark invitation.accepted = True (already done in accept method)
        
        # 6. Return JWT tokens + tenant info
        refresh = RefreshToken.for_user(user)
        
        # Get user's primary tenant (should be the one they just joined)
        try:
            primary_membership = user.memberships.filter(is_primary=True).first()
            if not primary_membership:
                # Set the invited tenant as primary if no primary exists
                membership = user.memberships.filter(tenant=invitation.tenant).first()
                if membership:
                    membership.is_primary = True
                    membership.save()
                    primary_membership = membership
        except:
            primary_membership = None
        
        tenant_id = str(primary_membership.tenant.id) if primary_membership else None
        
        return Response({
            'message': 'Invitation accepted successfully',
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'user': {
                'id': str(user.id),
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'tenant_id': tenant_id
            },
            'tenant': {
                'id': str(invitation.tenant.id),
                'name': invitation.tenant.name,
                'slug': invitation.tenant.slug
            } if invitation.tenant else None
        }, status=status.HTTP_200_OK)


class InvitationListView(APIView):
    """
    API view for listing tenant invitations.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        List all invitations for the current tenant.
        """
        try:
            # Get the current user's membership in the current tenant
            tenant_id = getattr(request, 'tenant_id', None)
            
            # If no tenant context, try to get user's primary tenant
            if not tenant_id:
                try:
                    primary_membership = Membership.objects.filter(
                        user=request.user,
                        is_active=True,
                        is_primary=True
                    ).first()
                    
                    if not primary_membership:
                        # Get any active membership
                        primary_membership = Membership.objects.filter(
                            user=request.user,
                            is_active=True
                        ).first()
                    
                    if not primary_membership:
                        return Response({
                            'error': 'No tenant membership found. Please ensure you are a member of a tenant.'
                        }, status=status.HTTP_400_BAD_REQUEST)
                    
                    current_tenant = primary_membership.tenant
                except Exception as e:
                    return Response({
                        'error': f'Error finding tenant membership: {str(e)}'
                    }, status=status.HTTP_400_BAD_REQUEST)
            else:
                from .models import Tenant
                current_tenant = Tenant.objects.get(id=tenant_id)
            
            # Get all invitations for this tenant
            invitations = Invitation.objects.filter(tenant=current_tenant).order_by('-created_at')
            
            # Serialize invitations
            invitation_data = []
            for invitation in invitations:
                invitation_data.append({
                    'id': str(invitation.id),
                    'email': invitation.email,
                    'role': invitation.role,
                    'status': 'accepted' if invitation.accepted else ('expired' if invitation.is_expired() else 'pending'),
                    'created_at': invitation.created_at.isoformat(),
                    'expires_at': invitation.expires_at.isoformat(),
                    'invited_by': {
                        'name': f"{invitation.invited_by.first_name} {invitation.invited_by.last_name}".strip() or invitation.invited_by.username,
                        'email': invitation.invited_by.email
                    }
                })
            
            return Response(invitation_data, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Error loading invitations: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class InvitationRevokeView(APIView):
    """
    API view for revoking tenant invitations.
    """
    permission_classes = [IsAuthenticated]

    def delete(self, request, invitation_id):
        """
        Revoke an invitation.
        """
        try:
            # Get the current user's membership in the current tenant
            tenant_id = getattr(request, 'tenant_id', None)
            
            # If no tenant context, try to get user's primary tenant
            if not tenant_id:
                try:
                    primary_membership = Membership.objects.filter(
                        user=request.user,
                        is_active=True,
                        is_primary=True
                    ).first()
                    
                    if not primary_membership:
                        # Get any active membership
                        primary_membership = Membership.objects.filter(
                            user=request.user,
                            is_active=True
                        ).first()
                    
                    if not primary_membership:
                        return Response({
                            'error': 'No tenant membership found. Please ensure you are a member of a tenant.'
                        }, status=status.HTTP_400_BAD_REQUEST)
                    
                    current_tenant = primary_membership.tenant
                except Exception as e:
                    return Response({
                        'error': f'Error finding tenant membership: {str(e)}'
                    }, status=status.HTTP_400_BAD_REQUEST)
            else:
                from .models import Tenant
                current_tenant = Tenant.objects.get(id=tenant_id)
            
            # Get the invitation
            try:
                invitation = Invitation.objects.get(id=invitation_id, tenant=current_tenant)
            except Invitation.DoesNotExist:
                return Response({
                    'error': 'Invitation not found'
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Check if user has permission to revoke (admin or the one who sent it)
            user_membership = Membership.objects.get(
                user=request.user,
                tenant=current_tenant,
                is_active=True
            )
            
            if user_membership.role not in ['admin'] and invitation.invited_by != request.user:
                return Response({
                    'error': 'Insufficient permissions. Only tenant administrators or the invitation sender can revoke invitations.'
                }, status=status.HTTP_403_FORBIDDEN)
            
            # Delete the invitation
            invitation.delete()
            
            return Response({
                'message': 'Invitation revoked successfully'
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                'error': f'Error revoking invitation: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ValidateInvitationView(APIView):
    """
    API view for validating invitation tokens.
    """
    permission_classes = [AllowAny]

    def get(self, request):
        """
        Validate an invitation token.
        """
        token = request.query_params.get('token')

        if not token:
            return Response({
                'error': 'Token is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            invitation = Invitation.objects.get(token=token)
        except Invitation.DoesNotExist:
            return Response({
                'error': 'Invalid invitation token'
            }, status=status.HTTP_404_NOT_FOUND)

        # Determine status
        if invitation.accepted:
            status_value = "accepted"
        elif invitation.is_expired():
            status_value = "expired"
        else:
            status_value = "valid"

        # Return invitation details
        return Response({
            'email': invitation.email,
            'tenant_name': invitation.tenant.name,
            'expiry': invitation.expires_at.isoformat(),
            'status': status_value
        }, status=status.HTTP_200_OK)


class WhoamiView(APIView):
    """
    API view to get current user information with memberships.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Get current user information and memberships.
        """
        user = request.user
        
        # Get all memberships for the user
        memberships = Membership.objects.filter(
            user=user,
            is_active=True
        ).select_related('tenant')
        
        # Serialize memberships
        memberships_data = []
        for membership in memberships:
            memberships_data.append({
                'id': str(membership.id),
                'tenant': {
                    'id': str(membership.tenant.id),
                    'name': membership.tenant.name,
                    'domain': getattr(membership.tenant, 'domain', ''),
                    'slug': membership.tenant.slug
                },
                'role': membership.role,
                'is_active': membership.is_active,
                'is_primary': membership.is_primary,
                'plan': getattr(membership, 'plan', 'Standard'),
                'created_at': membership.created_at.isoformat(),
                'joined_at': membership.joined_at.isoformat() if membership.joined_at else None
            })
        
        return Response({
            'id': str(user.id),
            'username': user.username,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'is_active': user.is_active,
            'is_verified': getattr(user, 'is_verified', False),
            'memberships': memberships_data
        }, status=status.HTTP_200_OK)
