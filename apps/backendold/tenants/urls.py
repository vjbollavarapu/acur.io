from django.urls import path
from . import views, tenant_views

urlpatterns = [
    # Tenant context and management
    path('context/', tenant_views.my_tenant_context, name='tenant-context'),
    path('switch/<uuid:tenant_id>/', tenant_views.switch_tenant, name='switch-tenant'),
    
    # SuperAdmin tenant management
    path('superadmin/', tenant_views.SuperAdminTenantListView.as_view(), name='superadmin-tenant-list'),
    path('superadmin/<uuid:pk>/', tenant_views.SuperAdminTenantDetailView.as_view(), name='superadmin-tenant-detail'),
    
    # Partner tenant management
    path('partner/', tenant_views.PartnerTenantListView.as_view(), name='partner-tenant-list'),
    path('partner/<uuid:pk>/', tenant_views.PartnerTenantDetailView.as_view(), name='partner-tenant-detail'),
    
    # Firm tenant management
    path('firm/', tenant_views.FirmTenantListView.as_view(), name='firm-tenant-list'),
    path('firm/<uuid:pk>/', tenant_views.FirmTenantDetailView.as_view(), name='firm-tenant-detail'),
    
    # Tenant hierarchy and stats
    path('<uuid:tenant_id>/hierarchy/', tenant_views.tenant_hierarchy, name='tenant-hierarchy'),
    path('<uuid:tenant_id>/stats/', tenant_views.tenant_stats, name='tenant-stats'),
    
    # Tenant users
    path('<uuid:tenant_id>/users/', tenant_views.TenantUserListView.as_view(), name='tenant-users'),
    path('<uuid:tenant_id>/users/<uuid:pk>/', tenant_views.TenantUserDetailView.as_view(), name='tenant-user-detail'),
    
    # Legacy endpoints (for backward compatibility)
    path('', views.TenantListView.as_view(), name='tenant-list'),
    path('my-tenants/', views.my_tenants, name='my-tenants'),
    path('<uuid:pk>/', views.TenantDetailView.as_view(), name='tenant-detail'),
    path('<uuid:tenant_id>/settings/', views.TenantSettingsView.as_view(), name='tenant-settings'),
    
    # Invitations
    path('<uuid:tenant_id>/invitations/', views.TenantInvitationsView.as_view(), name='tenant-invitations'),
    path('invitations/accept/<str:token>/', views.accept_invitation, name='accept-invitation'),
    
    # Partner Management
    path('partners/', views.PartnerListView.as_view(), name='partner-list'),
    path('partners/<uuid:pk>/', views.PartnerDetailView.as_view(), name='partner-detail'),
    path('partners/<uuid:partner_id>/approve/', views.approve_partner, name='approve-partner'),
    
    # Partner Subscriptions
    path('partners/<uuid:partner_id>/subscriptions/', views.PartnerSubscriptionListView.as_view(), name='partner-subscriptions'),
    path('subscriptions/', views.PartnerSubscriptionListView.as_view(), name='all-partner-subscriptions'),
    
    # Partner Earnings
    path('partners/<uuid:partner_id>/earnings/', views.PartnerEarningListView.as_view(), name='partner-earnings'),
    path('earnings/', views.PartnerEarningListView.as_view(), name='all-partner-earnings'),
    path('earnings/<uuid:earning_id>/mark-paid/', views.mark_commission_paid, name='mark-commission-paid'),
    
    # Partner Commission Reports
    path('partners/<uuid:partner_id>/reports/', views.PartnerCommissionReportListView.as_view(), name='partner-commission-reports'),
    path('reports/', views.PartnerCommissionReportListView.as_view(), name='all-partner-commission-reports'),
    
    # Partner Dashboard and Utilities
    path('partners/<uuid:partner_id>/dashboard-stats/', views.partner_dashboard_stats, name='partner-dashboard-stats'),
    path('calculate-commission/', views.calculate_commission, name='calculate-commission'),
]
