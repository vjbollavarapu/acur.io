"""
Utility functions for accounts app.
"""

import uuid
from django.utils import timezone
from datetime import timedelta


def generate_invite_token():
    """
    Generate a unique invitation token.
    
    Returns:
        str: A unique UUID string for the invitation token
    """
    return str(uuid.uuid4())


def get_invitation_expiry():
    """
    Get the default expiry time for invitations.
    
    Returns:
        datetime: Expiry time (default: 3 days from now)
    """
    return timezone.now() + timedelta(days=3)
