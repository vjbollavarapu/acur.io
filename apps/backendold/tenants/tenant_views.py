from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from .models import Tenant, TenantUser
from .middleware import TenantPermissionMixin, TenantContextMixin
from .serializers import (
    TenantSerializer, TenantCreateSerializer, TenantUserSerializer,
    TenantUserCreateSerializer, TenantStatsSerializer
)

User = get_user_model()


class SuperAdminTenantListView(generics.ListCreateAPIView, TenantPermissionMixin):
    """
    SuperAdmin: List and create all tenants
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TenantCreateSerializer
        return TenantSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'superadmin':
            return Tenant.objects.all()
        return Tenant.objects.none()
    
    def perform_create(self, serializer):
        # Only SuperAdmin can create tenants
        if self.request.user.role != 'superadmin':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only SuperAdmin can create tenants")
        
        tenant = serializer.save()
        
        # Create the creator as a tenant user with appropriate role
        creator_role = 'partneradmin' if tenant.type == 'partner' else 'firmadmin' if tenant.type == 'firm' else 'clientuser'
        TenantUser.objects.create(
            tenant=tenant,
            user=self.request.user,
            role=creator_role
        )


class SuperAdminTenantDetailView(generics.RetrieveUpdateDestroyAPIView, TenantPermissionMixin):
    """
    SuperAdmin: Retrieve, update or delete any tenant
    """
    serializer_class = TenantSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'superadmin':
            return Tenant.objects.all()
        return Tenant.objects.none()


class PartnerTenantListView(generics.ListCreateAPIView, TenantPermissionMixin):
    """
    PartnerAdmin: List and create firms under their partner tenant
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TenantCreateSerializer
        return TenantSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'partneradmin' and user.tenant and user.tenant.type == 'partner':
            # Return all child tenants (firms and clients)
            return user.tenant.get_all_child_tenants()
        return Tenant.objects.none()
    
    def perform_create(self, serializer):
        user = self.request.user
        if user.role != 'partneradmin' or not user.tenant or user.tenant.type != 'partner':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only PartnerAdmin can create firms")
        
        # Create firm under the partner
        tenant = serializer.save(
            type='firm',
            parent_tenant=user.tenant
        )
        
        # Create the creator as a firm admin
        TenantUser.objects.create(
            tenant=tenant,
            user=user,
            role='firmadmin'
        )


class PartnerTenantDetailView(generics.RetrieveUpdateDestroyAPIView, TenantPermissionMixin):
    """
    PartnerAdmin: Manage firms under their partner tenant
    """
    serializer_class = TenantSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'partneradmin' and user.tenant and user.tenant.type == 'partner':
            return user.tenant.get_all_child_tenants()
        return Tenant.objects.none()


class FirmTenantListView(generics.ListCreateAPIView, TenantPermissionMixin):
    """
    FirmAdmin: List and create clients under their firm
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TenantCreateSerializer
        return TenantSerializer
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'firmadmin' and user.tenant and user.tenant.type == 'firm':
            # Return all child tenants (clients)
            return user.tenant.get_all_child_tenants()
        return Tenant.objects.none()
    
    def perform_create(self, serializer):
        user = self.request.user
        if user.role != 'firmadmin' or not user.tenant or user.tenant.type != 'firm':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only FirmAdmin can create clients")
        
        # Create client under the firm
        tenant = serializer.save(
            type='client',
            parent_tenant=user.tenant
        )
        
        # Create the creator as a client user (they can be upgraded later)
        TenantUser.objects.create(
            tenant=tenant,
            user=user,
            role='clientuser'
        )


class FirmTenantDetailView(generics.RetrieveUpdateDestroyAPIView, TenantPermissionMixin):
    """
    FirmAdmin: Manage clients under their firm
    """
    serializer_class = TenantSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.role == 'firmadmin' and user.tenant and user.tenant.type == 'firm':
            return user.tenant.get_all_child_tenants()
        return Tenant.objects.none()


class TenantUserListView(generics.ListCreateAPIView, TenantPermissionMixin):
    """
    List and add users to a tenant
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TenantUserCreateSerializer
        return TenantUserSerializer
    
    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return TenantUser.objects.none()
            
        tenant_id = self.kwargs['tenant_id']
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Check permissions
        if not self.check_tenant_permission(tenant, ['superadmin', 'partneradmin', 'firmadmin']):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to manage users for this tenant")
        
        return TenantUser.objects.filter(tenant=tenant, is_active=True)
    
    def perform_create(self, serializer):
        tenant_id = self.kwargs['tenant_id']
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Check permissions
        if not self.check_tenant_permission(tenant, ['superadmin', 'partneradmin', 'firmadmin']):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to add users to this tenant")
        
        serializer.save(tenant=tenant)


class TenantUserDetailView(generics.RetrieveUpdateDestroyAPIView, TenantPermissionMixin):
    """
    Retrieve, update or remove a tenant user
    """
    serializer_class = TenantUserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        tenant_id = self.kwargs['tenant_id']
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        # Check permissions
        if not self.check_tenant_permission(tenant, ['superadmin', 'partneradmin', 'firmadmin']):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("You don't have permission to manage users for this tenant")
        
        return TenantUser.objects.filter(tenant_id=tenant_id, is_active=True)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def tenant_hierarchy(request, tenant_id):
    """
    Get tenant hierarchy
    """
    tenant = get_object_or_404(Tenant, id=tenant_id)
    user = request.user
    
    # Check permissions
    if not tenant.can_manage_tenant(tenant) and user.role != 'superadmin':
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied("You don't have permission to view this tenant hierarchy")
    
    hierarchy = tenant.get_tenant_hierarchy()
    serializer = TenantSerializer(hierarchy, many=True)
    
    return Response({
        'hierarchy': serializer.data,
        'current_tenant': TenantSerializer(tenant).data
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_tenant_context(request):
    """
    Get current user's tenant context
    """
    user = request.user
    
    context = {
        'user': {
            'id': user.id,
            'email': user.email,
            'role': user.role,
            'tenant_id': user.tenant.id if user.tenant else None,
        },
        'accessible_tenants': [],
        'current_tenant': None
    }
    
    if user.tenant:
        context['current_tenant'] = TenantSerializer(user.tenant).data
        
        # Get accessible tenants based on role
        if user.role == 'superadmin':
            context['accessible_tenants'] = TenantSerializer(Tenant.objects.all(), many=True).data
        elif user.role == 'partneradmin':
            accessible_tenants = [user.tenant] + user.tenant.get_all_child_tenants()
            context['accessible_tenants'] = TenantSerializer(accessible_tenants, many=True).data
        elif user.role == 'firmadmin':
            accessible_tenants = [user.tenant] + user.tenant.get_all_child_tenants()
            context['accessible_tenants'] = TenantSerializer(accessible_tenants, many=True).data
        elif user.role == 'clientuser':
            context['accessible_tenants'] = [TenantSerializer(user.tenant).data]
    
    return Response(context)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def switch_tenant(request, tenant_id):
    """
    Switch user's current tenant context
    """
    tenant = get_object_or_404(Tenant, id=tenant_id)
    user = request.user
    
    # Check if user has access to this tenant
    if user.role == 'superadmin':
        # SuperAdmin can switch to any tenant
        pass
    elif user.tenant and user.tenant.can_manage_tenant(tenant):
        # User can switch to tenants they can manage
        pass
    else:
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied("You don't have permission to switch to this tenant")
    
    # Update user's current tenant
    user.tenant = tenant
    user.save()
    
    return Response({
        'message': f'Switched to tenant: {tenant.name}',
        'tenant': TenantSerializer(tenant).data
    })


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def tenant_stats(request, tenant_id):
    """
    Get tenant statistics
    """
    tenant = get_object_or_404(Tenant, id=tenant_id)
    user = request.user
    
    # Check permissions
    if not tenant.can_manage_tenant(tenant) and user.role != 'superadmin':
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied("You don't have permission to view this tenant's statistics")
    
    # Calculate stats
    total_users = TenantUser.objects.filter(tenant=tenant, is_active=True).count()
    child_tenants = tenant.get_all_child_tenants()
    
    stats = {
        'total_users': total_users,
        'child_tenants_count': len(child_tenants),
        'tenant_type': tenant.type,
        'subscription_plan': tenant.subscription_plan,
        'status': tenant.status,
        'created_at': tenant.created_at,
    }
    
    serializer = TenantStatsSerializer(stats)
    return Response(serializer.data)
