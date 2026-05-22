from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count, Avg
from django.utils import timezone
from datetime import timedelta
import json
import logging

from .models import (
    SupportTicket, TicketComment, KnowledgeBaseArticle, 
    SupportFAQ, SupportSLA, SupportSurvey, SupportTeam,
    SupportAutomation
)
from tenants.models import Tenant

logger = logging.getLogger(__name__)


class SupportDashboardView(View):
    """
    Support dashboard with metrics and overview
    """
    
    def get(self, request):
        """Get support dashboard data"""
        tenant = getattr(request, 'tenant', None)
        user = request.user if hasattr(request, 'user') else None
        
        if not tenant:
            return JsonResponse({'error': 'Tenant context required'}, status=400)
        
        # Ticket metrics
        total_tickets = SupportTicket.objects.filter(tenant=tenant).count()
        open_tickets = SupportTicket.objects.filter(
            tenant=tenant, 
            status__in=['open', 'in_progress', 'pending_customer']
        ).count()
        
        # Priority breakdown
        priority_breakdown = SupportTicket.objects.filter(tenant=tenant).values('priority').annotate(
            count=Count('id')
        )
        
        # Category breakdown
        category_breakdown = SupportTicket.objects.filter(tenant=tenant).values('category').annotate(
            count=Count('id')
        )
        
        # SLA compliance
        sla_compliant = SupportTicket.objects.filter(
            tenant=tenant,
            sla_deadline__gte=timezone.now(),
            status__in=['resolved', 'closed']
        ).count()
        
        total_sla_tickets = SupportTicket.objects.filter(
            tenant=tenant,
            sla_deadline__isnull=False
        ).count()
        
        sla_compliance_rate = (sla_compliant / total_sla_tickets * 100) if total_sla_tickets > 0 else 0
        
        # Recent tickets
        recent_tickets = SupportTicket.objects.filter(tenant=tenant).order_by('-created_at')[:10].values(
            'id', 'title', 'status', 'priority', 'category', 'created_at'
        )
        
        # Knowledge base stats
        kb_articles = KnowledgeBaseArticle.objects.filter(
            Q(tenant=tenant) | Q(tenant__isnull=True),
            status='published'
        ).count()
        
        faq_count = SupportFAQ.objects.filter(
            Q(tenant=tenant) | Q(tenant__isnull=True)
        ).count()
        
        return JsonResponse({
            'tickets': {
                'total': total_tickets,
                'open': open_tickets,
                'priority_breakdown': list(priority_breakdown),
                'category_breakdown': list(category_breakdown),
                'sla_compliance_rate': sla_compliance_rate
            },
            'knowledge_base': {
                'articles': kb_articles,
                'faqs': faq_count
            },
            'recent_tickets': list(recent_tickets)
        })


@require_http_methods(["GET"])
def tickets_list(request):
    """List support tickets with filtering"""
    tenant = getattr(request, 'tenant', None)
    if not tenant:
        return JsonResponse({'error': 'Tenant context required'}, status=400)
    
    # Filtering parameters
    status = request.GET.get('status')
    priority = request.GET.get('priority')
    category = request.GET.get('category')
    assigned_to = request.GET.get('assigned_to')
    
    # Build query
    tickets = SupportTicket.objects.filter(tenant=tenant)
    
    if status:
        tickets = tickets.filter(status=status)
    if priority:
        tickets = tickets.filter(priority=priority)
    if category:
        tickets = tickets.filter(category=category)
    if assigned_to:
        tickets = tickets.filter(assigned_to_id=assigned_to)
    
    # Pagination
    page = int(request.GET.get('page', 1))
    page_size = int(request.GET.get('page_size', 20))
    start = (page - 1) * page_size
    end = start + page_size
    
    tickets_data = tickets.order_by('-created_at')[start:end].values(
        'id', 'title', 'status', 'priority', 'category', 
        'assigned_to__first_name', 'assigned_to__last_name',
        'created_at', 'updated_at', 'sla_deadline'
    )
    
    return JsonResponse({
        'tickets': list(tickets_data),
        'total_count': tickets.count(),
        'page': page,
        'page_size': page_size
    })


@require_http_methods(["POST"])
@csrf_exempt
def create_ticket(request):
    """Create a new support ticket"""
    try:
        data = json.loads(request.body)
        tenant = getattr(request, 'tenant', None)
        user = request.user if hasattr(request, 'user') else None
        
        if not tenant:
            return JsonResponse({'error': 'Tenant context required'}, status=400)
        
        if not user:
            return JsonResponse({'error': 'Authentication required'}, status=401)
        
        # Create ticket
        ticket = SupportTicket.objects.create(
            title=data['title'],
            description=data['description'],
            category=data.get('category', 'other'),
            priority=data.get('priority', 'medium'),
            created_by=user,
            tenant=tenant,
            tags=data.get('tags', []),
            attachments=data.get('attachments', [])
        )
        
        # Set SLA deadline based on priority
        sla = SupportSLA.objects.filter(
            tenant=tenant, 
            priority=ticket.priority,
            is_active=True
        ).first()
        
        if sla:
            ticket.sla_deadline = timezone.now() + timedelta(hours=sla.resolution_hours)
            ticket.save()
        
        # Check for automation rules
        automations = SupportAutomation.objects.filter(
            tenant=tenant,
            is_active=True,
            trigger_type='category',
            trigger_conditions__contains={'category': ticket.category}
        )
        
        for automation in automations:
            if automation.auto_assign and automation.auto_assign_to:
                ticket.assigned_to = automation.auto_assign_to
                ticket.save()
            
            if automation.auto_response:
                TicketComment.objects.create(
                    ticket=ticket,
                    author=automation.auto_assign_to or user,
                    content=automation.auto_response,
                    is_internal=False
                )
        
        return JsonResponse({
            'status': 'success',
            'message': 'Ticket created successfully',
            'ticket_id': ticket.id
        })
        
    except Exception as e:
        logger.error(f"Failed to create ticket: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def ticket_detail(request, ticket_id):
    """Get ticket details with comments"""
    tenant = getattr(request, 'tenant', None)
    if not tenant:
        return JsonResponse({'error': 'Tenant context required'}, status=400)
    
    try:
        ticket = SupportTicket.objects.get(id=ticket_id, tenant=tenant)
        
        ticket_data = {
            'id': ticket.id,
            'title': ticket.title,
            'description': ticket.description,
            'category': ticket.category,
            'priority': ticket.priority,
            'status': ticket.status,
            'assigned_to': {
                'id': ticket.assigned_to.id,
                'name': f"{ticket.assigned_to.first_name} {ticket.assigned_to.last_name}"
            } if ticket.assigned_to else None,
            'created_by': {
                'id': ticket.created_by.id,
                'name': f"{ticket.created_by.first_name} {ticket.created_by.last_name}"
            },
            'created_at': ticket.created_at,
            'updated_at': ticket.updated_at,
            'sla_deadline': ticket.sla_deadline,
            'tags': ticket.tags,
            'attachments': ticket.attachments
        }
        
        # Get comments
        comments = TicketComment.objects.filter(ticket=ticket).order_by('created_at').values(
            'id', 'content', 'author__first_name', 'author__last_name',
            'is_internal', 'created_at'
        )
        
        return JsonResponse({
            'ticket': ticket_data,
            'comments': list(comments)
        })
        
    except SupportTicket.DoesNotExist:
        return JsonResponse({'error': 'Ticket not found'}, status=404)


@require_http_methods(["POST"])
@csrf_exempt
def add_comment(request, ticket_id):
    """Add comment to ticket"""
    try:
        data = json.loads(request.body)
        tenant = getattr(request, 'tenant', None)
        user = request.user if hasattr(request, 'user') else None
        
        if not tenant or not user:
            return JsonResponse({'error': 'Authentication required'}, status=401)
        
        ticket = SupportTicket.objects.get(id=ticket_id, tenant=tenant)
        
        comment = TicketComment.objects.create(
            ticket=ticket,
            author=user,
            content=data['content'],
            is_internal=data.get('is_internal', False)
        )
        
        # Update ticket status if needed
        if ticket.status == 'open' and not data.get('is_internal', False):
            ticket.status = 'in_progress'
            ticket.save()
        
        return JsonResponse({
            'status': 'success',
            'message': 'Comment added successfully',
            'comment_id': comment.id
        })
        
    except SupportTicket.DoesNotExist:
        return JsonResponse({'error': 'Ticket not found'}, status=404)
    except Exception as e:
        logger.error(f"Failed to add comment: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def knowledge_base_search(request):
    """Search knowledge base articles"""
    query = request.GET.get('q', '')
    category = request.GET.get('category')
    tenant = getattr(request, 'tenant', None)
    
    # Build search query
    articles = KnowledgeBaseArticle.objects.filter(
        Q(tenant=tenant) | Q(tenant__isnull=True),
        status='published'
    )
    
    if query:
        articles = articles.filter(
            Q(title__icontains=query) | 
            Q(content__icontains=query) | 
            Q(summary__icontains=query)
        )
    
    if category:
        articles = articles.filter(category=category)
    
    # Get categories for filtering
    categories = KnowledgeBaseArticle.objects.filter(
        Q(tenant=tenant) | Q(tenant__isnull=True),
        status='published'
    ).values_list('category', flat=True).distinct()
    
    articles_data = articles.order_by('-view_count', '-published_at').values(
        'id', 'title', 'summary', 'category', 'view_count', 
        'helpful_count', 'published_at'
    )[:20]
    
    return JsonResponse({
        'articles': list(articles_data),
        'categories': list(categories)
    })


@require_http_methods(["GET"])
def faq_list(request):
    """List frequently asked questions"""
    tenant = getattr(request, 'tenant', None)
    category = request.GET.get('category')
    
    faqs = SupportFAQ.objects.filter(
        Q(tenant=tenant) | Q(tenant__isnull=True)
    )
    
    if category:
        faqs = faqs.filter(category=category)
    
    # Get categories
    categories = SupportFAQ.objects.filter(
        Q(tenant=tenant) | Q(tenant__isnull=True)
    ).values_list('category', flat=True).distinct()
    
    faqs_data = faqs.order_by('order', 'question').values(
        'id', 'question', 'answer', 'category', 'view_count', 'helpful_count'
    )
    
    return JsonResponse({
        'faqs': list(faqs_data),
        'categories': list(categories)
    })


@require_http_methods(["POST"])
@csrf_exempt
def submit_survey(request):
    """Submit customer satisfaction survey"""
    try:
        data = json.loads(request.body)
        tenant = getattr(request, 'tenant', None)
        user = request.user if hasattr(request, 'user') else None
        
        if not tenant or not user:
            return JsonResponse({'error': 'Authentication required'}, status=401)
        
        survey = SupportSurvey.objects.create(
            survey_type=data.get('survey_type', 'ticket_closure'),
            ticket_id=data.get('ticket_id'),
            satisfaction_rating=data['satisfaction_rating'],
            response_text=data.get('response_text', ''),
            respondent=user,
            tenant=tenant
        )
        
        return JsonResponse({
            'status': 'success',
            'message': 'Survey submitted successfully',
            'survey_id': survey.id
        })
        
    except Exception as e:
        logger.error(f"Failed to submit survey: {e}")
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def support_analytics(request):
    """Get support analytics and metrics"""
    tenant = getattr(request, 'tenant', None)
    if not tenant:
        return JsonResponse({'error': 'Tenant context required'}, status=400)
    
    # Time period
    days = int(request.GET.get('days', 30))
    start_date = timezone.now() - timedelta(days=days)
    
    # Ticket metrics
    tickets = SupportTicket.objects.filter(tenant=tenant, created_at__gte=start_date)
    
    total_tickets = tickets.count()
    resolved_tickets = tickets.filter(status__in=['resolved', 'closed']).count()
    resolution_rate = (resolved_tickets / total_tickets * 100) if total_tickets > 0 else 0
    
    # Average resolution time
    resolved_tickets_with_time = tickets.filter(
        status__in=['resolved', 'closed'],
        resolved_at__isnull=False
    )
    
    if resolved_tickets_with_time.exists():
        avg_resolution_time = resolved_tickets_with_time.aggregate(
            avg_time=Avg('resolved_at' - 'created_at')
        )['avg_time']
        avg_resolution_hours = avg_resolution_time.total_seconds() / 3600 if avg_resolution_time else 0
    else:
        avg_resolution_hours = 0
    
    # Customer satisfaction
    surveys = SupportSurvey.objects.filter(tenant=tenant, submitted_at__gte=start_date)
    avg_satisfaction = surveys.aggregate(avg_rating=Avg('satisfaction_rating'))['avg_rating'] or 0
    
    # Category breakdown
    category_breakdown = tickets.values('category').annotate(count=Count('id'))
    
    # Priority breakdown
    priority_breakdown = tickets.values('priority').annotate(count=Count('id'))
    
    return JsonResponse({
        'period_days': days,
        'total_tickets': total_tickets,
        'resolved_tickets': resolved_tickets,
        'resolution_rate': resolution_rate,
        'avg_resolution_hours': avg_resolution_hours,
        'avg_satisfaction': avg_satisfaction,
        'category_breakdown': list(category_breakdown),
        'priority_breakdown': list(priority_breakdown)
    })
