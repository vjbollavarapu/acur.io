from celery import shared_task
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model
from .models import Notification
from advisory.models import AdvisoryInsight
from creditcontrol.models import OverdueInvoice
import logging

logger = logging.getLogger(__name__)
User = get_user_model()

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_advisory_alert(self, user_id, tenant_id, insight_id):
    """
    Send advisory alert notification via email.
    
    Args:
        user_id: ID of the user to send the notification to
        tenant_id: ID of the tenant
        insight_id: ID of the AdvisoryInsight
    """
    try:
        # Get the user and insight
        user = User.objects.get(id=user_id)
        insight = AdvisoryInsight.objects.get(id=insight_id, tenant_id=tenant_id)
        
        # Prepare email context
        context = {
            'insight': insight,
            'user': user,
            'dashboard_url': f"{settings.FRONTEND_URL}/advisory",
            'company_name': getattr(settings, 'COMPANY_NAME', 'AcurIO')
        }
        
        # Render email template
        html_content = render_to_string('advisory_alert.html', context)
        
        # Send email
        send_mail(
            subject=f"Advisory Alert: {insight.title}",
            message=f"New advisory insight: {insight.title}\n\n{insight.recommendation}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_content,
            fail_silently=False
        )
        
        # Create notification record
        Notification.objects.create(
            tenant_id=tenant_id,
            title=f"Advisory Alert: {insight.title}",
            body=insight.recommendation,
            level="INFO",
            recipient=user,
            metadata={
                'insight_id': str(insight_id),
                'category': insight.category,
                'impact': insight.impact,
                'confidence': insight.confidence
            }
        )
        
        logger.info(f"Sent advisory alert to user {user.email} for insight {insight_id}")
        return f"Advisory alert sent to {user.email}"
        
    except User.DoesNotExist:
        logger.error(f"User {user_id} not found for advisory alert")
        return f"User {user_id} not found"
    except AdvisoryInsight.DoesNotExist:
        logger.error(f"AdvisoryInsight {insight_id} not found for tenant {tenant_id}")
        return f"AdvisoryInsight {insight_id} not found"
    except Exception as e:
        logger.error(f"Error sending advisory alert: {str(e)}")
        raise self.retry(exc=e, countdown=300)

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_credit_reminder(self, invoice_id):
    """
    Send credit reminder notification via email.
    
    Args:
        invoice_id: ID of the OverdueInvoice
    """
    try:
        # Get the overdue invoice
        invoice = OverdueInvoice.objects.get(id=invoice_id)
        
        # Prepare email context
        context = {
            'invoice': invoice,
            'company_name': getattr(settings, 'COMPANY_NAME', 'AcurIO'),
            'company_address': getattr(settings, 'COMPANY_ADDRESS', ''),
            'bank_details': getattr(settings, 'BANK_DETAILS', ''),
            'payment_url': getattr(settings, 'PAYMENT_URL', ''),
        }
        
        # Render email template
        html_content = render_to_string('credit_reminder.html', context)
        
        # Send email to customer (if email is stored in metadata or customer field)
        customer_email = None
        if hasattr(invoice, 'customer_email') and invoice.customer_email:
            customer_email = invoice.customer_email
        elif invoice.metadata and 'customer_email' in invoice.metadata:
            customer_email = invoice.metadata['customer_email']
        else:
            # Fallback: try to extract email from customer name or use a default
            customer_email = f"customer@{invoice.tenant.name.lower().replace(' ', '')}.com"
        
        send_mail(
            subject=f"Payment Reminder - Invoice {invoice.invoice_no}",
            message=f"Payment is overdue for invoice {invoice.invoice_no} in the amount of ${invoice.amount}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer_email],
            html_message=html_content,
            fail_silently=False
        )
        
        # Create notification for finance team
        finance_users = User.objects.filter(
            memberships__tenant_id=invoice.tenant_id,
            memberships__is_active=True,
            groups__name__in=['Finance', 'Admin']  # Assuming you have these groups
        ).distinct()
        
        for user in finance_users:
            Notification.objects.create(
                tenant_id=invoice.tenant_id,
                title=f"Credit Reminder Sent - {invoice.invoice_no}",
                body=f"Reminder email sent to {invoice.customer} for overdue invoice {invoice.invoice_no} (${invoice.amount})",
                level="ALERT",
                recipient=user,
                metadata={
                    'invoice_id': str(invoice_id),
                    'customer': invoice.customer,
                    'amount': float(invoice.amount),
                    'days_overdue': invoice.days_overdue
                }
            )
        
        logger.info(f"Sent credit reminder for invoice {invoice.invoice_no} to {customer_email}")
        return f"Credit reminder sent for invoice {invoice.invoice_no}"
        
    except OverdueInvoice.DoesNotExist:
        logger.error(f"OverdueInvoice {invoice_id} not found")
        return f"OverdueInvoice {invoice_id} not found"
    except Exception as e:
        logger.error(f"Error sending credit reminder: {str(e)}")
        raise self.retry(exc=e, countdown=300)

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def create_notification(self, tenant_id, title, body, level="INFO", recipient_id=None, metadata=None):
    """
    Create a notification record.
    
    Args:
        tenant_id: ID of the tenant
        title: Notification title
        body: Notification body
        level: Notification level (INFO, WARN, ALERT)
        recipient_id: ID of the recipient user (None for broadcast)
        metadata: Additional metadata dict
    """
    try:
        recipient = None
        if recipient_id:
            recipient = User.objects.get(id=recipient_id)
        
        notification = Notification.objects.create(
            tenant_id=tenant_id,
            title=title,
            body=body,
            level=level,
            recipient=recipient,
            metadata=metadata or {}
        )
        
        logger.info(f"Created notification {notification.id} for tenant {tenant_id}")
        return f"Notification {notification.id} created"
        
    except User.DoesNotExist:
        logger.error(f"User {recipient_id} not found for notification")
        return f"User {recipient_id} not found"
    except Exception as e:
        logger.error(f"Error creating notification: {str(e)}")
        raise self.retry(exc=e, countdown=300)
