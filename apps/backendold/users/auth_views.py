from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import User, UserSession, AuditLog
from .auth_serializers import (
    CustomTokenObtainPairSerializer, UserRegistrationSerializer,
    PasswordResetSerializer, PasswordResetConfirmSerializer,
    MFASetupSerializer, MFAVerifySerializer
)
from .utils import generate_mfa_secret, verify_mfa_token, send_mfa_email
import pyotp
import qrcode
import io
import base64

User = get_user_model()


class CustomTokenObtainPairView(TokenObtainPairView):
    """
    Custom JWT login view with audit logging
    """
    serializer_class = CustomTokenObtainPairSerializer
    
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == 200:
            # Get user from request data
            email = request.data.get('email')
            user = User.objects.filter(email=email).first()
            
            if user:
                # Create audit log
                AuditLog.objects.create(
                    user=user,
                    action='LOGIN',
                    details={
                        'ip_address': self.get_client_ip(request),
                        'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                        'timestamp': timezone.now().isoformat()
                    }
                )
                
                # Create user session
                UserSession.objects.create(
                    user=user,
                    session_token=response.data.get('access'),
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    is_active=True
                )
        
        return response
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class CustomTokenRefreshView(TokenRefreshView):
    """
    Custom JWT refresh view
    """
    pass


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    """
    Logout view that blacklists the refresh token
    """
    try:
        refresh_token = request.data["refresh"]
        token = RefreshToken(refresh_token)
        token.blacklist()
        
        # Create audit log
        AuditLog.objects.create(
            user=request.user,
            action='LOGOUT',
            details={
                'ip_address': get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                'timestamp': timezone.now().isoformat()
            }
        )
        
        # Deactivate user session
        UserSession.objects.filter(
            user=request.user,
            session_token=request.auth.token
        ).update(is_active=False)
        
        return Response({"message": "Logout successful"}, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def register_view(request):
    """
    User registration view
    """
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        
        # Create audit log
        AuditLog.objects.create(
            user=user,
            action='REGISTER',
            details={
                'ip_address': get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                'timestamp': timezone.now().isoformat()
            }
        )
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            'message': 'User registered successfully',
            'user': {
                'id': user.id,
                'email': user.email,
                'role': user.role,
                'tenant': user.tenant.name if user.tenant else None
            },
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def password_reset_request(request):
    """
    Request password reset via email
    """
    serializer = PasswordResetSerializer(data=request.data)
    if serializer.is_valid():
        email = serializer.validated_data['email']
        user = User.objects.filter(email=email).first()
        
        if user:
            # Generate reset token
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # Create audit log
            AuditLog.objects.create(
                user=user,
                action='PASSWORD_RESET_REQUEST',
                details={
                    'ip_address': get_client_ip(request),
                    'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            # Send reset email
            reset_url = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}/"
            send_mail(
                'Password Reset Request',
                f'Click the link to reset your password: {reset_url}',
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
        
        # Always return success to prevent email enumeration
        return Response({
            'message': 'If the email exists, a password reset link has been sent.'
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def password_reset_confirm(request):
    """
    Confirm password reset with token
    """
    serializer = PasswordResetConfirmSerializer(data=request.data)
    if serializer.is_valid():
        uid = serializer.validated_data['uid']
        token = serializer.validated_data['token']
        new_password = serializer.validated_data['new_password']
        
        try:
            user_id = force_str(urlsafe_base64_decode(uid))
            user = User.objects.get(pk=user_id)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({'error': 'Invalid reset link'}, status=status.HTTP_400_BAD_REQUEST)
        
        if default_token_generator.check_token(user, token):
            user.set_password(new_password)
            user.save()
            
            # Create audit log
            AuditLog.objects.create(
                user=user,
                action='PASSWORD_RESET_COMPLETE',
                details={
                    'ip_address': get_client_ip(request),
                    'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            return Response({'message': 'Password reset successful'}, status=status.HTTP_200_OK)
        else:
            return Response({'error': 'Invalid or expired reset link'}, status=status.HTTP_400_BAD_REQUEST)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mfa_setup(request):
    """
    Setup MFA for user
    """
    serializer = MFASetupSerializer(data=request.data)
    if serializer.is_valid():
        mfa_type = serializer.validated_data['mfa_type']
        
        if mfa_type == 'authenticator':
            # Generate secret for authenticator app
            secret = generate_mfa_secret()
            user = request.user
            user.mfa_secret = secret
            user.mfa_enabled = True
            user.save()
            
            # Generate QR code
            totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
                name=user.email,
                issuer_name="Acurio"
            )
            
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(totp_uri)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            qr_code = base64.b64encode(buffer.getvalue()).decode()
            
            # Create audit log
            AuditLog.objects.create(
                user=user,
                action='MFA_SETUP',
                details={
                    'mfa_type': mfa_type,
                    'ip_address': get_client_ip(request),
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            return Response({
                'secret': secret,
                'qr_code': qr_code,
                'message': 'MFA setup successful. Scan QR code with authenticator app.'
            }, status=status.HTTP_200_OK)
        
        elif mfa_type == 'email':
            user = request.user
            user.mfa_enabled = True
            user.save()
            
            # Create audit log
            AuditLog.objects.create(
                user=user,
                action='MFA_SETUP',
                details={
                    'mfa_type': mfa_type,
                    'ip_address': get_client_ip(request),
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            return Response({
                'message': 'Email MFA enabled successfully.'
            }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mfa_verify(request):
    """
    Verify MFA token
    """
    serializer = MFAVerifySerializer(data=request.data)
    if serializer.is_valid():
        token = serializer.validated_data['token']
        user = request.user
        
        if verify_mfa_token(user, token):
            # Create audit log
            AuditLog.objects.create(
                user=user,
                action='MFA_VERIFY_SUCCESS',
                details={
                    'ip_address': get_client_ip(request),
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            return Response({
                'message': 'MFA verification successful'
            }, status=status.HTTP_200_OK)
        else:
            # Create audit log for failed attempt
            AuditLog.objects.create(
                user=user,
                action='MFA_VERIFY_FAILED',
                details={
                    'ip_address': get_client_ip(request),
                    'timestamp': timezone.now().isoformat()
                }
            )
            
            return Response({
                'error': 'Invalid MFA token'
            }, status=status.HTTP_400_BAD_REQUEST)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mfa_disable(request):
    """
    Disable MFA for user
    """
    user = request.user
    user.mfa_enabled = False
    user.mfa_secret = None
    user.save()
    
    # Create audit log
    AuditLog.objects.create(
        user=user,
        action='MFA_DISABLE',
        details={
            'ip_address': get_client_ip(request),
            'timestamp': timezone.now().isoformat()
        }
    )
    
    return Response({
        'message': 'MFA disabled successfully'
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_profile(request):
    """
    Get current user profile
    """
    user = request.user
    return Response({
        'id': user.id,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'role': user.role,
        'tenant': user.tenant.name if user.tenant else None,
        'mfa_enabled': user.mfa_enabled,
        'is_verified': user.is_verified,
        'created_at': user.created_at,
        'last_login': user.last_login
    })


@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_profile(request):
    """
    Update user profile
    """
    user = request.user
    data = request.data
    
    # Update allowed fields
    if 'first_name' in data:
        user.first_name = data['first_name']
    if 'last_name' in data:
        user.last_name = data['last_name']
    if 'phone' in data:
        user.phone = data['phone']
    
    user.save()
    
    # Create audit log
    AuditLog.objects.create(
        user=user,
        action='PROFILE_UPDATE',
        details={
            'updated_fields': list(data.keys()),
            'ip_address': get_client_ip(request),
            'timestamp': timezone.now().isoformat()
        }
    )
    
    return Response({
        'message': 'Profile updated successfully',
        'user': {
            'id': user.id,
            'email': user.email,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'phone': user.phone,
            'role': user.role,
            'tenant': user.tenant.name if user.tenant else None
        }
    })


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip