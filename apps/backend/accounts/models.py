"""
Accounts app models for multi-tenant user management.

Provides User, Tenant, and Membership models with Row-Based Multi-Tenancy.
"""

import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from core.models import BaseModel


class User(AbstractUser):
    """
    Extended User model with multi-tenant support.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        validators=[RegexValidator(r'^\+?1?\d{9,15}$', 'Enter a valid phone number.')]
    )
    is_verified = models.BooleanField(default=False)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    timezone = models.CharField(max_length=50, default='UTC')
    
    # Multi-tenant fields
    default_tenant = models.ForeignKey(
        'Tenant', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='default_users'
    )
    
    # Override groups and user_permissions to avoid conflicts
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='accounts_user_set',
        related_query_name='accounts_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='accounts_user_set',
        related_query_name='accounts_user',
    )
    
    class Meta:
        db_table = 'accounts_user'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
    
    def __str__(self):
        return f"{self.username} ({self.email})"
    
    def get_tenants(self):
        """Get all tenants this user has access to."""
        return Tenant.objects.filter(memberships__user=self, memberships__is_active=True)
    
    def get_current_tenant(self):
        """Get the user's current tenant context."""
        if hasattr(self, 'tenant_context'):
            return self.tenant_context.current_tenant_id
        return None


class Tenant(BaseModel):
    """
    Tenant model representing an organization.
    
    Each tenant is completely isolated from others.
    """
    
    name = models.CharField(max_length=255, db_index=True)
    slug = models.SlugField(unique=True, max_length=100)
    description = models.TextField(blank=True)
    
    # Contact information
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Address
    address_line1 = models.CharField(max_length=255, blank=True)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    
    # Status and settings
    is_active = models.BooleanField(default=True, db_index=True)
    is_trial = models.BooleanField(default=True)
    trial_ends_at = models.DateTimeField(null=True, blank=True)
    
    # Subscription information
    subscription_plan = models.CharField(max_length=50, default='free')
    max_users = models.PositiveIntegerField(default=5)
    max_storage_gb = models.PositiveIntegerField(default=1)
    
    # Settings
    settings = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'accounts_tenant'
        verbose_name = 'Tenant'
        verbose_name_plural = 'Tenants'
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def get_members(self):
        """Get all active members of this tenant."""
        return User.objects.filter(
            memberships__tenant=self,
            memberships__is_active=True
        )
    
    def get_admins(self):
        """Get all admin members of this tenant."""
        return User.objects.filter(
            memberships__tenant=self,
            memberships__role='admin',
            memberships__is_active=True
        )
    
    def add_member(self, user, role='user', invited_by=None):
        """Add a user as a member of this tenant."""
        membership, created = Membership.objects.get_or_create(
            user=user,
            tenant=self,
            defaults={
                'role': role,
                'invited_by': invited_by,
                'is_active': True
            }
        )
        return membership


class Membership(BaseModel):
    """
    Membership model linking users to tenants with roles.
    
    This is the core of the multi-tenant system.
    """
    
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('user', 'User'),
        ('viewer', 'Viewer'),
        ('guest', 'Guest'),
    ]
    
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='memberships')
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='memberships')
    
    # Role and permissions
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    permissions = models.JSONField(default=dict, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True, db_index=True)
    is_primary = models.BooleanField(default=False, help_text="Primary tenant for this user")
    
    # Invitation tracking
    invited_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='invited_memberships'
    )
    invited_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    
    # Access tracking
    last_accessed = models.DateTimeField(null=True, blank=True)
    access_count = models.PositiveIntegerField(default=0)
    joined_at = models.DateTimeField(null=True, blank=True, help_text="When the user joined this tenant")
    
    class Meta:
        db_table = 'accounts_membership'
        verbose_name = 'Membership'
        verbose_name_plural = 'Memberships'
        unique_together = ['user', 'tenant']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['tenant', 'is_active']),
            models.Index(fields=['role']),
        ]
    
    def __str__(self):
        return f"{self.user.username} in {self.tenant.name} ({self.role})"
    
    def has_permission(self, permission):
        """Check if this membership has a specific permission."""
        if self.role == 'admin':
            return True
        return permission in self.permissions.get('allowed', [])
    
    def grant_permission(self, permission):
        """Grant a permission to this membership."""
        if 'allowed' not in self.permissions:
            self.permissions['allowed'] = []
        if permission not in self.permissions['allowed']:
            self.permissions['allowed'].append(permission)
            self.save(update_fields=['permissions'])
    
    def revoke_permission(self, permission):
        """Revoke a permission from this membership."""
        if 'allowed' in self.permissions and permission in self.permissions['allowed']:
            self.permissions['allowed'].remove(permission)
            self.save(update_fields=['permissions'])


class UserProfile(BaseModel):
    """
    Extended user profile information.
    """
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Personal information
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(blank=True)
    
    # Preferences
    language = models.CharField(max_length=10, default='en')
    theme = models.CharField(max_length=20, default='light')
    notifications_enabled = models.BooleanField(default=True)
    
    # Professional information
    job_title = models.CharField(max_length=100, blank=True)
    department = models.CharField(max_length=100, blank=True)
    
    class Meta:
        db_table = 'accounts_userprofile'
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'
    
    def __str__(self):
        return f"Profile for {self.user.username}"
    
    @property
    def full_name(self):
        """Get the user's full name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.user.username


class Invitation(BaseModel):
    """
    Invitation model for inviting users to join tenants.
    """
    
    email = models.EmailField(help_text="Email address of the invited user")
    tenant = models.ForeignKey(
        Tenant, 
        on_delete=models.CASCADE, 
        related_name='invitations',
        help_text="Tenant the user is being invited to"
    )
    token = models.CharField(
        max_length=255, 
        unique=True, 
        help_text="Unique token for the invitation"
    )
    expires_at = models.DateTimeField(help_text="When the invitation expires")
    accepted = models.BooleanField(
        default=False, 
        help_text="Whether the invitation has been accepted"
    )
    
    # Invitation details
    role = models.CharField(
        max_length=20, 
        choices=Membership.ROLE_CHOICES, 
        default='user',
        help_text="Role the user will have in the tenant"
    )
    invited_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_invitations',
        help_text="User who sent the invitation"
    )
    
    # Optional user reference if user already exists
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='received_invitations',
        help_text="User if they already exist in the system"
    )
    
    class Meta:
        db_table = 'accounts_invitation'
        verbose_name = 'Invitation'
        verbose_name_plural = 'Invitations'
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['token']),
            models.Index(fields=['expires_at']),
            models.Index(fields=['accepted']),
        ]
    
    def __str__(self):
        return f"Invitation for {self.email} to {self.tenant.name}"
    
    def is_expired(self):
        """Check if the invitation has expired."""
        from django.utils import timezone
        return timezone.now() > self.expires_at
    
    def accept(self, user=None):
        """Accept the invitation and create membership."""
        from django.utils import timezone
        
        if self.accepted:
            return False, "Invitation already accepted"
        
        if self.is_expired():
            return False, "Invitation has expired"
        
        # Use provided user or find by email
        if not user:
            try:
                user = User.objects.get(email=self.email)
            except User.DoesNotExist:
                return False, "User not found"
        
        # Create or update membership
        membership, created = Membership.objects.get_or_create(
            user=user,
            tenant=self.tenant,
            defaults={
                'role': self.role,
                'is_active': True,
                'invited_by': self.invited_by,
                'accepted_at': timezone.now(),
                'joined_at': timezone.now()
            }
        )
        
        if not created:
            # Update existing membership
            membership.role = self.role
            membership.is_active = True
            membership.invited_by = self.invited_by
            membership.accepted_at = timezone.now()
            membership.joined_at = timezone.now()
            membership.save()
        
        # Mark invitation as accepted
        self.accepted = True
        self.user = user
        self.save()
        
        return True, "Invitation accepted successfully"
