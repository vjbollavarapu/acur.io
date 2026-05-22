from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from .models import (
    Tenant, TenantUser, TenantInvitation, TenantSettings,
    Partner, PartnerSubscription, PartnerEarning, PartnerCommissionReport
)
from .serializers import (
    TenantSerializer, TenantCreateSerializer, TenantUserSerializer,
    TenantUserCreateSerializer, TenantInvitationSerializer,
    TenantInvitationCreateSerializer, TenantSettingsSerializer,
    TenantStatsSerializer, PartnerSerializer, PartnerCreateSerializer,
    PartnerSubscriptionSerializer, PartnerSubscriptionCreateSerializer,
    PartnerEarningSerializer, PartnerCommissionReportSerializer,
    PartnerCommissionReportCreateSerializer, CommissionCalculationRequestSerializer,
    CommissionCalculationResponseSerializer, PartnerDashboardStatsSerializer
)
from .commission_service import CommissionService


@extend_schema(exclude=True)
class TenantListView(generics.ListCreateAPIView):
    """
    List and create tenants
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TenantCreateSerializer
        return TenantSerializer
    
    def get_queryset(self):
        user = self.request.user
        # Return tenants where user is a member
        return Tenant.objects.filter(
            tenant_users__user=user,
            tenant_users__is_active=True
        ).distinct()
    
    def perform_create(self, serializer):
        tenant = serializer.save()
        # Add creator as owner
        TenantUser.objects.create(
            tenant=tenant,
            user=self.request.user,
            role='owner'
        )


@extend_schema(exclude=True)
class TenantDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a tenant
    """
    serializer_class = TenantSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated:
            return Tenant.objects.none()
        return Tenant.objects.filter(
            tenant_users__user=user,
            tenant_users__is_active=True
        ).distinct()
    
    def get_permissions(self):
        if not self.request.user.is_authenticated:
            return [permissions.IsAuthenticated()]
            
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            # Only owners and admins can modify
            try:
                tenant = self.get_object()
                user_membership = TenantUser.objects.filter(
                    tenant=tenant,
                    user=self.request.user,
                    is_active=True
                ).first()
                
                if not user_membership or user_membership.role not in ['owner', 'admin']:
                    return [permissions.IsAdminUser()]
            except:
                return [permissions.IsAuthenticated()]
        
        return super().get_permissions()


class TenantUsersView(generics.ListCreateAPIView):
    """
    List and add users to a tenant
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TenantUserCreateSerializer
        return TenantUserSerializer
    
    def get_queryset(self):
        tenant_id = self.kwargs['tenant_id']
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Check if user has permission to view tenant users
        self.check_tenant_permission(tenant, ['owner', 'admin', 'manager'])
        
        return TenantUser.objects.filter(tenant=tenant, is_active=True)
    
    def perform_create(self, serializer):
        tenant_id = self.kwargs['tenant_id']
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Check if user has permission to add users
        self.check_tenant_permission(tenant, ['owner', 'admin'])
        
        serializer.save(tenant=tenant)
    
    def check_tenant_permission(self, tenant, allowed_roles):
        user_membership = TenantUser.objects.filter(
            tenant=tenant,
            user=self.request.user,
            is_active=True
        ).first()
        
        if not user_membership or user_membership.role not in allowed_roles:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to perform this action.")


class TenantUserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or remove a tenant user
    """
    serializer_class = TenantUserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        tenant_id = self.kwargs['tenant_id']
        return TenantUser.objects.filter(tenant_id=tenant_id, is_active=True)
    
    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            # Only owners and admins can modify user roles
            tenant_id = self.kwargs['tenant_id']
            tenant = get_object_or_404(Tenant, id=tenant_id)
            user_membership = TenantUser.objects.filter(
                tenant=tenant,
                user=self.request.user,
                is_active=True
            ).first()
            
            if not user_membership or user_membership.role not in ['owner', 'admin']:
                return [permissions.IsAdminUser()]
        
        return super().get_permissions()


class TenantInvitationsView(generics.ListCreateAPIView):
    """
    List and create tenant invitations
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TenantInvitationCreateSerializer
        return TenantInvitationSerializer
    
    def get_queryset(self):
        tenant_id = self.kwargs['tenant_id']
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Check if user has permission to view invitations
        self.check_tenant_permission(tenant, ['owner', 'admin', 'manager'])
        
        return TenantInvitation.objects.filter(tenant=tenant)
    
    def perform_create(self, serializer):
        tenant_id = self.kwargs['tenant_id']
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Check if user has permission to create invitations
        self.check_tenant_permission(tenant, ['owner', 'admin'])
        
        serializer.save(tenant=tenant)
    
    def check_tenant_permission(self, tenant, allowed_roles):
        user_membership = TenantUser.objects.filter(
            tenant=tenant,
            user=self.request.user,
            is_active=True
        ).first()
        
        if not user_membership or user_membership.role not in allowed_roles:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to perform this action.")


class TenantSettingsView(generics.RetrieveUpdateAPIView):
    """
    Retrieve and update tenant settings
    """
    serializer_class = TenantSettingsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        tenant_id = self.kwargs['tenant_id']
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Check if user has permission to view settings
        self.check_tenant_permission(tenant, ['owner', 'admin'])
        
        settings, created = TenantSettings.objects.get_or_create(tenant=tenant)
        return settings
    
    def get_permissions(self):
        if not self.request.user.is_authenticated:
            return [permissions.IsAuthenticated()]
            
        if self.request.method in ['PUT', 'PATCH']:
            # Only owners and admins can modify settings
            try:
                tenant_id = self.kwargs.get('tenant_id')
                if not tenant_id:
                    return [permissions.IsAuthenticated()]
                    
                tenant = get_object_or_404(Tenant, id=tenant_id)
                user_membership = TenantUser.objects.filter(
                    tenant=tenant,
                    user=self.request.user,
                    is_active=True
                ).first()
                
                if not user_membership or user_membership.role not in ['owner', 'admin']:
                    return [permissions.IsAdminUser()]
            except:
                return [permissions.IsAuthenticated()]
        
        return super().get_permissions()
    
    def check_tenant_permission(self, tenant, allowed_roles):
        user_membership = TenantUser.objects.filter(
            tenant=tenant,
            user=self.request.user,
            is_active=True
        ).first()
        
        if not user_membership or user_membership.role not in allowed_roles:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to perform this action.")


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def tenant_stats(request, tenant_id):
    """
    Get tenant statistics
    """
    tenant = get_object_or_404(Tenant, id=tenant_id)
    
    # Check if user has permission to view stats
    user_membership = TenantUser.objects.filter(
        tenant=tenant,
        user=request.user,
        is_active=True
    ).first()
    
    if not user_membership:
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied("You don't have permission to view this tenant.")
    
    # Calculate stats
    total_users = TenantUser.objects.filter(tenant=tenant, is_active=True).count()
    active_users = TenantUser.objects.filter(tenant=tenant, is_active=True).count()
    pending_invitations = TenantInvitation.objects.filter(
        tenant=tenant, status='pending'
    ).count()
    
    # Mock data volume usage (replace with actual calculation)
    data_volume_used = 0
    data_volume_percentage = 0
    
    # Calculate days until trial expires
    days_until_trial_expires = None
    if tenant.trial_ends_at:
        from django.utils import timezone
        now = timezone.now()
        if tenant.trial_ends_at > now:
            days_until_trial_expires = (tenant.trial_ends_at - now).days
    
    stats = {
        'total_users': total_users,
        'active_users': active_users,
        'pending_invitations': pending_invitations,
        'data_volume_used': data_volume_used,
        'data_volume_percentage': data_volume_percentage,
        'subscription_status': tenant.status,
        'days_until_trial_expires': days_until_trial_expires,
    }
    
    serializer = TenantStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def accept_invitation(request, token):
    """
    Accept a tenant invitation
    """
    try:
        invitation = TenantInvitation.objects.get(
            token=token,
            status='pending'
        )
        
        if invitation.is_expired():
            return Response(
                {'error': 'Invitation has expired'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if user already exists
        if invitation.email != request.user.email:
            return Response(
                {'error': 'Invitation email does not match your account'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create tenant user relationship
        tenant_user, created = TenantUser.objects.get_or_create(
            tenant=invitation.tenant,
            user=request.user,
            defaults={
                'role': invitation.role,
                'invited_by': invitation.invited_by
            }
        )
        
        if not created:
            return Response(
                {'error': 'You are already a member of this tenant'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update invitation status
        invitation.status = 'accepted'
        invitation.save()
        
        return Response({
            'message': 'Invitation accepted successfully',
            'tenant': TenantSerializer(invitation.tenant).data
        })
        
    except TenantInvitation.DoesNotExist:
        return Response(
            {'error': 'Invalid invitation token'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_tenants(request):
    """
    Get current user's tenants
    """
    user_tenants = Tenant.objects.filter(
        tenant_users__user=request.user,
        tenant_users__is_active=True
    ).distinct()
    
    serializer = TenantSerializer(user_tenants, many=True)
    return Response(serializer.data)


# Partner Views
class PartnerListView(generics.ListCreateAPIView):
    """
    List and create partners
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PartnerCreateSerializer
        return PartnerSerializer
    
    def get_queryset(self):
        # Only super admins and partner admins can view all partners
        user = self.request.user
        if user.is_superuser:
            return Partner.objects.all()
        
        # Partner admins can view their own partner profile
        user_tenants = Tenant.objects.filter(
            tenant_users__user=user,
            tenant_users__is_active=True,
            tenant_users__role__in=['partneradmin', 'superadmin']
        ).distinct()
        
        return Partner.objects.filter(tenant__in=user_tenants)


class PartnerDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a partner
    """
    serializer_class = PartnerSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_superuser:
            return Partner.objects.all()
        
        # Partner admins can view their own partner profile
        user_tenants = Tenant.objects.filter(
            tenant_users__user=user,
            tenant_users__is_active=True,
            tenant_users__role__in=['partneradmin', 'superadmin']
        ).distinct()
        
        return Partner.objects.filter(tenant__in=user_tenants)
    
    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            # Only super admins can modify partners
            return [permissions.IsAdminUser()]
        return super().get_permissions()


class PartnerSubscriptionListView(generics.ListCreateAPIView):
    """
    List and create partner subscriptions
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PartnerSubscriptionCreateSerializer
        return PartnerSubscriptionSerializer
    
    def get_queryset(self):
        partner_id = self.kwargs.get('partner_id')
        if partner_id:
            partner = get_object_or_404(Partner, id=partner_id)
            self.check_partner_access(partner)
            return PartnerSubscription.objects.filter(partner=partner)
        
        # List all subscriptions if user is super admin
        if self.request.user.is_superuser:
            return PartnerSubscription.objects.all()
        
        # Otherwise, return empty queryset
        return PartnerSubscription.objects.none()
    
    def perform_create(self, serializer):
        partner_id = self.kwargs.get('partner_id')
        if partner_id:
            partner = get_object_or_404(Partner, id=partner_id)
            self.check_partner_access(partner)
            
            # Use commission service to create subscription with commission
            subscription = CommissionService.create_subscription_with_commission(
                partner=partner,
                tenant=serializer.validated_data['tenant'],
                subscription_data=serializer.validated_data
            )
            return subscription
        
        return serializer.save()
    
    def check_partner_access(self, partner):
        user = self.request.user
        if user.is_superuser:
            return
        
        # Check if user has access to this partner
        user_tenants = Tenant.objects.filter(
            tenant_users__user=user,
            tenant_users__is_active=True,
            tenant_users__role__in=['partneradmin', 'superadmin']
        ).distinct()
        
        if partner.tenant not in user_tenants:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to access this partner.")


class PartnerEarningListView(generics.ListAPIView):
    """
    List partner earnings
    """
    serializer_class = PartnerEarningSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        partner_id = self.kwargs.get('partner_id')
        if partner_id:
            partner = get_object_or_404(Partner, id=partner_id)
            self.check_partner_access(partner)
            return PartnerEarning.objects.filter(partner=partner)
        
        # List all earnings if user is super admin
        if self.request.user.is_superuser:
            return PartnerEarning.objects.all()
        
        # Otherwise, return empty queryset
        return PartnerEarning.objects.none()
    
    def check_partner_access(self, partner):
        user = self.request.user
        if user.is_superuser:
            return
        
        # Check if user has access to this partner
        user_tenants = Tenant.objects.filter(
            tenant_users__user=user,
            tenant_users__is_active=True,
            tenant_users__role__in=['partneradmin', 'superadmin']
        ).distinct()
        
        if partner.tenant not in user_tenants:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to access this partner.")


class PartnerCommissionReportListView(generics.ListCreateAPIView):
    """
    List and create partner commission reports
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PartnerCommissionReportCreateSerializer
        return PartnerCommissionReportSerializer
    
    def get_queryset(self):
        partner_id = self.kwargs.get('partner_id')
        if partner_id:
            partner = get_object_or_404(Partner, id=partner_id)
            self.check_partner_access(partner)
            return PartnerCommissionReport.objects.filter(partner=partner)
        
        # List all reports if user is super admin
        if self.request.user.is_superuser:
            return PartnerCommissionReport.objects.all()
        
        # Otherwise, return empty queryset
        return PartnerCommissionReport.objects.none()
    
    def perform_create(self, serializer):
        partner_id = self.kwargs.get('partner_id')
        if partner_id:
            partner = get_object_or_404(Partner, id=partner_id)
            self.check_partner_access(partner)
            
            # Use commission service to generate report
            report = CommissionService.generate_monthly_commission_report(
                partner=partner,
                year=serializer.validated_data['report_year'],
                month=serializer.validated_data['report_month'],
                generated_by=self.request.user
            )
            return report
        
        return serializer.save()
    
    def check_partner_access(self, partner):
        user = self.request.user
        if user.is_superuser:
            return
        
        # Check if user has access to this partner
        user_tenants = Tenant.objects.filter(
            tenant_users__user=user,
            tenant_users__is_active=True,
            tenant_users__role__in=['partneradmin', 'superadmin']
        ).distinct()
        
        if partner.tenant not in user_tenants:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to access this partner.")


# Partner API Views
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def calculate_commission(request):
    """
    Calculate commission for a partner
    """
    serializer = CommissionCalculationRequestSerializer(data=request.data)
    if serializer.is_valid():
        try:
            partner = get_object_or_404(Partner, id=serializer.validated_data['partner_id'])
            
            # Check if user has access to this partner
            user = request.user
            if not user.is_superuser:
                user_tenants = Tenant.objects.filter(
                    tenant_users__user=user,
                    tenant_users__is_active=True,
                    tenant_users__role__in=['partneradmin', 'superadmin']
                ).distinct()
                
                if partner.tenant not in user_tenants:
                    from rest_framework.exceptions import PermissionDenied
                    raise PermissionDenied("You don't have permission to access this partner.")
            
            # Calculate commission
            calculation = CommissionService.calculate_commission(
                partner=partner,
                subscription_amount=serializer.validated_data['subscription_amount'],
                subscription_plan=serializer.validated_data.get('subscription_plan')
            )
            
            response_serializer = CommissionCalculationResponseSerializer(calculation)
            return Response(response_serializer.data)
            
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def partner_dashboard_stats(request, partner_id):
    """
    Get partner dashboard statistics
    """
    partner = get_object_or_404(Partner, id=partner_id)
    
    # Check if user has access to this partner
    user = request.user
    if not user.is_superuser:
        user_tenants = Tenant.objects.filter(
            tenant_users__user=user,
            tenant_users__is_active=True,
            tenant_users__role__in=['partneradmin', 'superadmin']
        ).distinct()
        
        if partner.tenant not in user_tenants:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to access this partner.")
    
    try:
        stats = CommissionService.get_partner_dashboard_stats(partner)
        serializer = PartnerDashboardStatsSerializer(stats)
        return Response(serializer.data)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_commission_paid(request, earning_id):
    """
    Mark a commission earning as paid
    """
    earning = get_object_or_404(PartnerEarning, id=earning_id)
    
    # Check if user has access to this earning
    user = request.user
    if not user.is_superuser:
        user_tenants = Tenant.objects.filter(
            tenant_users__user=user,
            tenant_users__is_active=True,
            tenant_users__role__in=['partneradmin', 'superadmin']
        ).distinct()
        
        if earning.partner.tenant not in user_tenants:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to access this earning.")
    
    try:
        payment_reference = request.data.get('payment_reference')
        payment_method = request.data.get('payment_method')
        
        updated_earning = CommissionService.mark_commission_as_paid(
            earning=earning,
            payment_reference=payment_reference,
            payment_method=payment_method
        )
        
        serializer = PartnerEarningSerializer(updated_earning)
        return Response(serializer.data)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def approve_partner(request, partner_id):
    """
    Approve a partner
    """
    partner = get_object_or_404(Partner, id=partner_id)
    
    # Only super admins can approve partners
    if not request.user.is_superuser:
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied("Only super admins can approve partners.")
    
    try:
        partner.is_approved = True
        partner.approved_by = request.user
        partner.approved_at = timezone.now()
        partner.save()
        
        serializer = PartnerSerializer(partner)
        return Response(serializer.data)
        
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )