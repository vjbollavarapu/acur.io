"""
Accounts serializers for user and tenant management.

Provides serializers for User, Tenant, Membership, and related models.
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import User, Tenant, Membership, UserProfile


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model.
    """
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'phone', 'is_active', 'is_verified', 'timezone',
            'date_joined', 'last_login'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login']
        extra_kwargs = {
            'email': {'required': True},
            'username': {'required': True}
        }
    
    def validate_email(self, value):
        """Validate email uniqueness."""
        if self.instance and self.instance.email == value:
            return value
        
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email already exists.")
        
        return value
    
    def validate_username(self, value):
        """Validate username uniqueness."""
        if self.instance and self.instance.username == value:
            return value
        
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("User with this username already exists.")
        
        return value


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.
    """
    
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone'
        ]
    
    def validate(self, attrs):
        """Validate password confirmation."""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Passwords don't match.")
        return attrs
    
    def create(self, validated_data):
        """Create a new user."""
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for UserProfile model.
    """
    
    class Meta:
        model = UserProfile
        fields = [
            'id', 'first_name', 'last_name', 'avatar', 'bio',
            'language', 'theme', 'notifications_enabled',
            'job_title', 'department', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    @property
    def full_name(self):
        """Get the user's full name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.user.username


class TenantSerializer(serializers.ModelSerializer):
    """
    Serializer for Tenant model.
    """
    
    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'slug', 'description', 'email', 'phone', 'website',
            'address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country',
            'is_active', 'is_trial', 'trial_ends_at', 'subscription_plan',
            'max_users', 'max_storage_gb', 'settings', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def validate_slug(self, value):
        """Validate slug uniqueness."""
        if self.instance and self.instance.slug == value:
            return value
        
        if Tenant.objects.filter(slug=value).exists():
            raise serializers.ValidationError("Tenant with this slug already exists.")
        
        return value


class TenantRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for tenant registration.
    """
    
    class Meta:
        model = Tenant
        fields = [
            'name', 'slug', 'description', 'email', 'phone', 'website',
            'address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country'
        ]
    
    def create(self, validated_data):
        """Create a new tenant."""
        tenant = Tenant.objects.create(**validated_data)
        return tenant


class MembershipSerializer(serializers.ModelSerializer):
    """
    Serializer for Membership model.
    """
    
    user = UserSerializer(read_only=True)
    tenant = TenantSerializer(read_only=True)
    user_id = serializers.UUIDField(write_only=True)
    tenant_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = Membership
        fields = [
            'id', 'user', 'tenant', 'user_id', 'tenant_id', 'role', 'permissions',
            'is_active', 'is_primary', 'invited_by', 'invited_at', 'accepted_at',
            'last_accessed', 'access_count', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'invited_at', 'accepted_at', 'last_accessed', 'access_count',
            'created_at', 'updated_at'
        ]
    
    def validate_role(self, value):
        """Validate role choice."""
        valid_roles = [choice[0] for choice in Membership.ROLE_CHOICES]
        if value not in valid_roles:
            raise serializers.ValidationError(f"Invalid role. Must be one of: {valid_roles}")
        return value


class MembershipInviteSerializer(serializers.Serializer):
    """
    Serializer for membership invitations.
    """
    
    email = serializers.EmailField()
    role = serializers.ChoiceField(choices=Membership.ROLE_CHOICES, default='user')
    message = serializers.CharField(max_length=500, required=False)
    
    def validate_email(self, value):
        """Validate that user exists."""
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email does not exist.")
        return value


class LoginSerializer(serializers.Serializer):
    """
    Serializer for user login.
    Accepts either username or email for authentication.
    """
    
    email = serializers.CharField(required=False, allow_blank=True)
    username = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField()
    
    def validate(self, attrs):
        """Validate user credentials."""
        email = attrs.get('email', '').strip()
        username = attrs.get('username', '').strip()
        password = attrs.get('password')
        
        # Check if either email or username is provided
        if not email and not username:
            raise serializers.ValidationError("Must provide either email or username.")
        
        if not password:
            raise serializers.ValidationError("Password is required.")
        
        # Try to authenticate with email first, then username
        user = None
        if email:
            # Try to find user by email
            try:
                user_obj = User.objects.get(email=email)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass
        
        # If email authentication failed, try username
        if not user and username:
            user = authenticate(username=username, password=password)
        
        if not user:
            raise serializers.ValidationError("Invalid credentials.")
        
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled.")
        
        attrs['user'] = user
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    """
    Serializer for password change.
    """
    
    old_password = serializers.CharField()
    new_password = serializers.CharField(validators=[validate_password])
    new_password_confirm = serializers.CharField()
    
    def validate_old_password(self, value):
        """Validate old password."""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value
    
    def validate(self, attrs):
        """Validate password confirmation."""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match.")
        return attrs
    
    def save(self):
        """Change user password."""
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


class ResetPasswordSerializer(serializers.Serializer):
    """
    Serializer for password reset request.
    """
    
    email = serializers.EmailField()
    
    def validate_email(self, value):
        """Validate that user exists."""
        if not User.objects.filter(email=value).exists():
            raise serializers.ValidationError("User with this email does not exist.")
        return value


class ConfirmResetPasswordSerializer(serializers.Serializer):
    """
    Serializer for password reset confirmation.
    """
    
    token = serializers.CharField()
    new_password = serializers.CharField(validators=[validate_password])
    new_password_confirm = serializers.CharField()
    
    def validate(self, attrs):
        """Validate password confirmation."""
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError("Passwords don't match.")
        return attrs
