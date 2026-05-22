from rest_framework import serializers
from .models import WaitlistEntry


class WaitlistEntrySerializer(serializers.ModelSerializer):
    """Serializer for WaitlistEntry model"""
    
    full_name = serializers.ReadOnlyField()
    
    class Meta:
        model = WaitlistEntry
        fields = [
            'id', 'email', 'company', 'first_name', 'last_name', 'job_title', 'phone',
            'status', 'position', 'source', 'referral_code', 'notes',
            'created_at', 'updated_at', 'confirmed_at', 'invited_at',
            'metadata', 'full_name'
        ]
        read_only_fields = ['id', 'position', 'created_at', 'updated_at', 'confirmed_at', 'invited_at']


class WaitlistEntryCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating waitlist entries"""
    
    class Meta:
        model = WaitlistEntry
        fields = ['email', 'company', 'first_name', 'last_name', 'job_title', 'phone', 'source', 'referral_code']
    
    def validate_email(self, value):
        """Check if email already exists in waitlist"""
        if WaitlistEntry.objects.filter(email=value).exists():
            raise serializers.ValidationError("This email is already on our waitlist.")
        return value


class WaitlistStatsSerializer(serializers.Serializer):
    """Serializer for waitlist statistics"""
    
    total_count = serializers.IntegerField()
    pending_count = serializers.IntegerField()
    confirmed_count = serializers.IntegerField()
    invited_count = serializers.IntegerField()
    converted_count = serializers.IntegerField()
    recent_signups = serializers.IntegerField(help_text="Signups in last 7 days")
