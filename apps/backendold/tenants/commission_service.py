"""
Commission Service for Partner Management

This service handles commission calculations, report generation,
and partner earnings management.
"""

from django.db import models
from django.utils import timezone
from decimal import Decimal
from datetime import datetime, timedelta
import logging

from .models import Partner, PartnerSubscription, PartnerEarning, PartnerCommissionReport

logger = logging.getLogger(__name__)


class CommissionService:
    """Service class for handling commission calculations and management"""
    
    @staticmethod
    def calculate_commission(partner, subscription_amount, subscription_plan=None):
        """
        Calculate commission for a partner based on their commission rules
        
        Args:
            partner: Partner instance
            subscription_amount: Decimal amount of the subscription
            subscription_plan: Optional subscription plan name
            
        Returns:
            dict: Commission calculation details
        """
        try:
            base_commission = partner.calculate_commission(subscription_amount)
            
            # Additional calculations for hybrid commission types
            breakdown = {
                'base_amount': subscription_amount,
                'commission_type': partner.commission_type,
                'commission_rate': partner.commission_percentage,
                'fixed_fee': partner.fixed_fee_amount,
                'minimum_commission': partner.minimum_commission,
                'maximum_commission': partner.maximum_commission,
                'calculated_commission': base_commission
            }
            
            if partner.commission_type == 'percentage':
                breakdown['percentage_amount'] = subscription_amount * (partner.commission_percentage / 100)
                breakdown['fixed_amount'] = Decimal('0.00')
            elif partner.commission_type == 'fixed_fee':
                breakdown['percentage_amount'] = Decimal('0.00')
                breakdown['fixed_amount'] = partner.fixed_fee_amount
            elif partner.commission_type == 'hybrid':
                breakdown['percentage_amount'] = subscription_amount * (partner.commission_percentage / 100)
                breakdown['fixed_amount'] = partner.fixed_fee_amount
            
            # Check if minimum/maximum limits were applied
            if base_commission == partner.minimum_commission and partner.minimum_commission > 0:
                breakdown['minimum_applied'] = True
            else:
                breakdown['minimum_applied'] = False
                
            if base_commission == partner.maximum_commission and partner.maximum_commission < Decimal('10000.00'):
                breakdown['maximum_applied'] = True
            else:
                breakdown['maximum_applied'] = False
            
            return {
                'commission_amount': base_commission,
                'commission_type': partner.commission_type,
                'commission_rate': partner.commission_percentage,
                'calculation_breakdown': breakdown
            }
            
        except Exception as e:
            logger.error(f"Error calculating commission for partner {partner.id}: {str(e)}")
            raise
    
    @staticmethod
    def create_subscription_with_commission(partner, tenant, subscription_data):
        """
        Create a new subscription and associated commission earning
        
        Args:
            partner: Partner instance
            tenant: Tenant instance
            subscription_data: dict containing subscription details
            
        Returns:
            PartnerSubscription: Created subscription instance
        """
        try:
            subscription_amount = subscription_data['subscription_amount']
            
            # Calculate commission
            commission_calculation = CommissionService.calculate_commission(
                partner, subscription_amount, subscription_data.get('subscription_plan')
            )
            
            # Create subscription
            subscription = PartnerSubscription.objects.create(
                partner=partner,
                tenant=tenant,
                commission_amount=commission_calculation['commission_amount'],
                commission_percentage=partner.commission_percentage,
                commission_type=partner.commission_type,
                **subscription_data
            )
            
            # Create earning record
            PartnerEarning.objects.create(
                partner=partner,
                partner_subscription=subscription,
                commission_amount=commission_calculation['commission_amount'],
                base_amount=subscription_amount,
                commission_rate=partner.commission_percentage,
                description=f"Commission for {subscription.subscription_plan} subscription",
                earned_at=timezone.now()
            )
            
            # Update partner statistics
            partner.total_subscriptions_created += 1
            partner.total_revenue_generated += subscription_amount
            partner.total_commissions_earned += commission_calculation['commission_amount']
            partner.save()
            
            logger.info(f"Created subscription {subscription.id} with commission {commission_calculation['commission_amount']}")
            
            return subscription
            
        except Exception as e:
            logger.error(f"Error creating subscription with commission: {str(e)}")
            raise
    
    @staticmethod
    def generate_monthly_commission_report(partner, year, month, generated_by=None):
        """
        Generate a monthly commission report for a partner
        
        Args:
            partner: Partner instance
            year: Report year
            month: Report month (1-12)
            generated_by: User who generated the report
            
        Returns:
            PartnerCommissionReport: Generated report instance
        """
        try:
            # Get earnings for the month
            earnings = PartnerEarning.objects.filter(
                partner=partner,
                created_at__year=year,
                created_at__month=month
            )
            
            # Get subscriptions for the month
            subscriptions = PartnerSubscription.objects.filter(
                partner=partner,
                created_at__year=year,
                created_at__month=month
            )
            
            # Calculate totals
            total_subscriptions = subscriptions.count()
            total_revenue = subscriptions.aggregate(
                total=models.Sum('subscription_amount')
            )['total'] or Decimal('0.00')
            
            total_commissions = earnings.aggregate(
                total=models.Sum('commission_amount')
            )['total'] or Decimal('0.00')
            
            total_commissions_paid = earnings.filter(
                payment_status='paid'
            ).aggregate(
                total=models.Sum('commission_amount')
            )['total'] or Decimal('0.00')
            
            total_commissions_pending = total_commissions - total_commissions_paid
            
            # Create detailed report data
            report_data = {
                'earnings_breakdown': [
                    {
                        'earning_id': str(earning.id),
                        'subscription_id': str(earning.partner_subscription.id),
                        'tenant_name': earning.partner_subscription.tenant.name,
                        'subscription_plan': earning.partner_subscription.subscription_plan,
                        'base_amount': float(earning.base_amount),
                        'commission_amount': float(earning.commission_amount),
                        'commission_rate': float(earning.commission_rate),
                        'payment_status': earning.payment_status,
                        'earned_at': earning.earned_at.isoformat()
                    }
                    for earning in earnings
                ],
                'subscription_summary': [
                    {
                        'subscription_id': str(sub.id),
                        'tenant_name': sub.tenant.name,
                        'subscription_plan': sub.subscription_plan,
                        'subscription_amount': float(sub.subscription_amount),
                        'commission_amount': float(sub.commission_amount),
                        'billing_cycle': sub.billing_cycle,
                        'status': sub.status
                    }
                    for sub in subscriptions
                ],
                'commission_type_breakdown': CommissionService._get_commission_type_breakdown(earnings),
                'payment_status_breakdown': CommissionService._get_payment_status_breakdown(earnings)
            }
            
            # Create or update report
            report, created = PartnerCommissionReport.objects.update_or_create(
                partner=partner,
                report_year=year,
                report_month=month,
                defaults={
                    'total_subscriptions': total_subscriptions,
                    'total_revenue': total_revenue,
                    'total_commissions': total_commissions,
                    'total_commissions_paid': total_commissions_paid,
                    'total_commissions_pending': total_commissions_pending,
                    'status': 'generated',
                    'generated_by': generated_by,
                    'generated_at': timezone.now(),
                    'report_data': report_data
                }
            )
            
            logger.info(f"Generated commission report for {partner.tenant.name} - {year}-{month:02d}")
            
            return report
            
        except Exception as e:
            logger.error(f"Error generating commission report: {str(e)}")
            raise
    
    @staticmethod
    def _get_commission_type_breakdown(earnings):
        """Get breakdown by commission type"""
        breakdown = {}
        for earning in earnings:
            commission_type = earning.partner_subscription.commission_type
            if commission_type not in breakdown:
                breakdown[commission_type] = {
                    'count': 0,
                    'total_amount': Decimal('0.00')
                }
            breakdown[commission_type]['count'] += 1
            breakdown[commission_type]['total_amount'] += earning.commission_amount
        
        # Convert Decimal to float for JSON serialization
        for key in breakdown:
            breakdown[key]['total_amount'] = float(breakdown[key]['total_amount'])
        
        return breakdown
    
    @staticmethod
    def _get_payment_status_breakdown(earnings):
        """Get breakdown by payment status"""
        breakdown = {}
        for earning in earnings:
            status = earning.payment_status
            if status not in breakdown:
                breakdown[status] = {
                    'count': 0,
                    'total_amount': Decimal('0.00')
                }
            breakdown[status]['count'] += 1
            breakdown[status]['total_amount'] += earning.commission_amount
        
        # Convert Decimal to float for JSON serialization
        for key in breakdown:
            breakdown[key]['total_amount'] = float(breakdown[key]['total_amount'])
        
        return breakdown
    
    @staticmethod
    def get_partner_dashboard_stats(partner, year=None, month=None):
        """
        Get comprehensive dashboard statistics for a partner
        
        Args:
            partner: Partner instance
            year: Optional year filter (defaults to current year)
            month: Optional month filter (defaults to current month)
            
        Returns:
            dict: Dashboard statistics
        """
        try:
            now = timezone.now()
            current_year = year or now.year
            current_month = month or now.month
            
            # Current month stats
            current_month_earnings = PartnerEarning.objects.filter(
                partner=partner,
                created_at__year=current_year,
                created_at__month=current_month
            ).aggregate(
                total=models.Sum('commission_amount')
            )['total'] or Decimal('0.00')
            
            current_month_subscriptions = PartnerSubscription.objects.filter(
                partner=partner,
                created_at__year=current_year,
                created_at__month=current_month
            ).count()
            
            current_month_revenue = PartnerSubscription.objects.filter(
                partner=partner,
                created_at__year=current_year,
                created_at__month=current_month
            ).aggregate(
                total=models.Sum('subscription_amount')
            )['total'] or Decimal('0.00')
            
            # Year-to-date stats
            ytd_earnings = PartnerEarning.objects.filter(
                partner=partner,
                created_at__year=current_year
            ).aggregate(
                total=models.Sum('commission_amount')
            )['total'] or Decimal('0.00')
            
            ytd_subscriptions = PartnerSubscription.objects.filter(
                partner=partner,
                created_at__year=current_year
            ).count()
            
            ytd_revenue = PartnerSubscription.objects.filter(
                partner=partner,
                created_at__year=current_year
            ).aggregate(
                total=models.Sum('subscription_amount')
            )['total'] or Decimal('0.00')
            
            # All-time stats
            total_earnings = partner.total_commissions_earned
            total_subscriptions = partner.total_subscriptions_created
            total_revenue = partner.total_revenue_generated
            
            # Pending commissions
            pending_commissions = PartnerEarning.objects.filter(
                partner=partner,
                payment_status='pending'
            ).aggregate(
                total=models.Sum('commission_amount')
            )['total'] or Decimal('0.00')
            
            # Calculate next payment date (assuming monthly payments)
            next_payment_date = None
            if pending_commissions > 0:
                # Assume payments are made on the 15th of each month
                next_payment_date = now.replace(day=15) + timedelta(days=32)
                next_payment_date = next_payment_date.replace(day=15)
            
            # Performance metrics
            average_commission_per_subscription = Decimal('0.00')
            if total_subscriptions > 0:
                average_commission_per_subscription = total_earnings / total_subscriptions
            
            return {
                'partner_name': partner.tenant.name,
                'partner_code': partner.partner_code,
                'status': partner.status,
                'current_month_earnings': float(current_month_earnings),
                'current_month_subscriptions': current_month_subscriptions,
                'current_month_revenue': float(current_month_revenue),
                'ytd_earnings': float(ytd_earnings),
                'ytd_subscriptions': ytd_subscriptions,
                'ytd_revenue': float(ytd_revenue),
                'total_earnings': float(total_earnings),
                'total_subscriptions': total_subscriptions,
                'total_revenue': float(total_revenue),
                'pending_commissions': float(pending_commissions),
                'next_payment_date': next_payment_date.date() if next_payment_date else None,
                'average_commission_per_subscription': float(average_commission_per_subscription),
                'commission_rate': float(partner.commission_percentage)
            }
            
        except Exception as e:
            logger.error(f"Error getting partner dashboard stats: {str(e)}")
            raise
    
    @staticmethod
    def mark_commission_as_paid(earning, payment_reference=None, payment_method=None):
        """
        Mark a commission earning as paid
        
        Args:
            earning: PartnerEarning instance
            payment_reference: Optional payment reference
            payment_method: Optional payment method
            
        Returns:
            PartnerEarning: Updated earning instance
        """
        try:
            earning.payment_status = 'paid'
            earning.payment_date = timezone.now()
            if payment_reference:
                earning.payment_reference = payment_reference
            if payment_method:
                earning.payment_method = payment_method
            earning.save()
            
            # Update subscription commission paid status
            earning.partner_subscription.is_commission_paid = True
            earning.partner_subscription.commission_paid_at = timezone.now()
            earning.partner_subscription.save()
            
            logger.info(f"Marked commission {earning.id} as paid")
            
            return earning
            
        except Exception as e:
            logger.error(f"Error marking commission as paid: {str(e)}")
            raise
