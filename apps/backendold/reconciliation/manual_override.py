"""
Manual Override APIs for AI Match Suggestions

This module provides APIs for users to accept, reject, or modify AI-generated match suggestions.
"""

import logging
from typing import Dict, Any, Optional
from django.db import transaction
from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from .models import (
    AIMatch, AIExplanation, Transaction, ReconciliationJob, 
    ReconciliationVersion, MatchRule
)

User = get_user_model()
logger = logging.getLogger(__name__)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def accept_ai_match(request, match_id):
    """
    Accept an AI-generated match suggestion
    """
    try:
        with transaction.atomic():
            # Get the AI match
            ai_match = AIMatch.objects.select_for_update().get(
                id=match_id,
                tenant=request.user.tenant
            )
            
            if ai_match.status != 'suggested':
                return Response({
                    'error': 'Match is not in suggested status'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Update AI match status
            ai_match.status = 'accepted'
            ai_match.reviewed_by = request.user
            ai_match.reviewed_at = timezone.now()
            ai_match.review_notes = request.data.get('notes', '')
            ai_match.save()
            
            # Update source transaction
            source_tx = ai_match.source_transaction
            source_tx.status = 'matched'
            source_tx.matched_transaction = ai_match.target_transaction
            source_tx.match_confidence = ai_match.confidence_score
            source_tx.save()
            
            # Update target transaction
            target_tx = ai_match.target_transaction
            target_tx.status = 'matched'
            target_tx.matched_transaction = source_tx
            target_tx.match_confidence = ai_match.confidence_score
            target_tx.save()
            
            # Update match rule success rate
            _update_rule_success_rate(ai_match)
            
            # Create version snapshot
            _create_override_version(ai_match.reconciliation_job, request.user, 'accept', {
                'match_id': str(match_id),
                'confidence_score': ai_match.confidence_score,
                'match_type': ai_match.match_type
            })
            
            logger.info(f"AI match {match_id} accepted by user {request.user.id}")
            
            return Response({
                'message': 'Match accepted successfully',
                'match_id': str(match_id),
                'status': 'accepted'
            })
            
    except AIMatch.DoesNotExist:
        return Response({
            'error': 'AI match not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error accepting AI match {match_id}: {str(e)}")
        return Response({
            'error': 'Failed to accept match'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reject_ai_match(request, match_id):
    """
    Reject an AI-generated match suggestion
    """
    try:
        with transaction.atomic():
            # Get the AI match
            ai_match = AIMatch.objects.select_for_update().get(
                id=match_id,
                tenant=request.user.tenant
            )
            
            if ai_match.status != 'suggested':
                return Response({
                    'error': 'Match is not in suggested status'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Update AI match status
            ai_match.status = 'rejected'
            ai_match.reviewed_by = request.user
            ai_match.reviewed_at = timezone.now()
            ai_match.review_notes = request.data.get('notes', '')
            ai_match.save()
            
            # Reset transaction statuses if they were previously matched
            source_tx = ai_match.source_transaction
            if source_tx.status == 'matched':
                source_tx.status = 'unmatched'
                source_tx.matched_transaction = None
                source_tx.match_confidence = None
                source_tx.save()
            
            target_tx = ai_match.target_transaction
            if target_tx.status == 'matched':
                target_tx.status = 'unmatched'
                target_tx.matched_transaction = None
                target_tx.match_confidence = None
                target_tx.save()
            
            # Update match rule success rate
            _update_rule_success_rate(ai_match, is_success=False)
            
            # Create version snapshot
            _create_override_version(ai_match.reconciliation_job, request.user, 'reject', {
                'match_id': str(match_id),
                'confidence_score': ai_match.confidence_score,
                'match_type': ai_match.match_type,
                'rejection_reason': request.data.get('reason', '')
            })
            
            logger.info(f"AI match {match_id} rejected by user {request.user.id}")
            
            return Response({
                'message': 'Match rejected successfully',
                'match_id': str(match_id),
                'status': 'rejected'
            })
            
    except AIMatch.DoesNotExist:
        return Response({
            'error': 'AI match not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error rejecting AI match {match_id}: {str(e)}")
        return Response({
            'error': 'Failed to reject match'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_manual_match(request):
    """
    Create a manual match between two transactions
    """
    try:
        with transaction.atomic():
            source_tx_id = request.data.get('source_transaction_id')
            target_tx_id = request.data.get('target_transaction_id')
            notes = request.data.get('notes', '')
            
            if not source_tx_id or not target_tx_id:
                return Response({
                    'error': 'Both source and target transaction IDs are required'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Get transactions
            source_tx = Transaction.objects.get(
                id=source_tx_id,
                tenant=request.user.tenant
            )
            target_tx = Transaction.objects.get(
                id=target_tx_id,
                tenant=request.user.tenant
            )
            
            # Check if transactions are already matched
            if source_tx.status == 'matched' or target_tx.status == 'matched':
                return Response({
                    'error': 'One or both transactions are already matched'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Create manual AI match record
            ai_match = AIMatch.objects.create(
                tenant=request.user.tenant,
                source_transaction=source_tx,
                target_transaction=target_tx,
                match_type='manual',
                confidence_score=1.0,  # Manual matches have 100% confidence
                status='accepted',
                reviewed_by=request.user,
                reviewed_at=timezone.now(),
                review_notes=notes,
                matching_factors=['manual_override'],
                similarity_scores={
                    'amount': 1.0,
                    'date': 1.0,
                    'description': 1.0
                }
            )
            
            # Update transaction statuses
            source_tx.status = 'matched'
            source_tx.matched_transaction = target_tx
            source_tx.match_confidence = 1.0
            source_tx.save()
            
            target_tx.status = 'matched'
            target_tx.matched_transaction = source_tx
            target_tx.match_confidence = 1.0
            target_tx.save()
            
            # Create version snapshot
            reconciliation_job = source_tx.import_record.reconciliation_jobs.first() if hasattr(source_tx, 'import_record') else None
            if reconciliation_job:
                _create_override_version(reconciliation_job, request.user, 'manual_match', {
                    'source_transaction_id': str(source_tx_id),
                    'target_transaction_id': str(target_tx_id),
                    'notes': notes
                })
            
            logger.info(f"Manual match created between {source_tx_id} and {target_tx_id} by user {request.user.id}")
            
            return Response({
                'message': 'Manual match created successfully',
                'match_id': str(ai_match.id),
                'source_transaction_id': str(source_tx_id),
                'target_transaction_id': str(target_tx_id)
            })
            
    except Transaction.DoesNotExist:
        return Response({
            'error': 'One or both transactions not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error creating manual match: {str(e)}")
        return Response({
            'error': 'Failed to create manual match'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resolve_explanation(request, explanation_id):
    """
    Mark an AI explanation as resolved
    """
    try:
        explanation = AIExplanation.objects.get(
            id=explanation_id,
            tenant=request.user.tenant
        )
        
        if explanation.is_resolved:
            return Response({
                'error': 'Explanation is already resolved'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update explanation
        explanation.is_resolved = True
        explanation.resolved_by = request.user
        explanation.resolved_at = timezone.now()
        explanation.resolution_notes = request.data.get('resolution_notes', '')
        explanation.save()
        
        logger.info(f"AI explanation {explanation_id} resolved by user {request.user.id}")
        
        return Response({
            'message': 'Explanation resolved successfully',
            'explanation_id': str(explanation_id)
        })
        
    except AIExplanation.DoesNotExist:
        return Response({
            'error': 'AI explanation not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error resolving explanation {explanation_id}: {str(e)}")
        return Response({
            'error': 'Failed to resolve explanation'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def batch_accept_matches(request):
    """
    Accept multiple AI matches in batch
    """
    try:
        match_ids = request.data.get('match_ids', [])
        notes = request.data.get('notes', '')
        
        if not match_ids:
            return Response({
                'error': 'No match IDs provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        accepted_count = 0
        failed_matches = []
        
        with transaction.atomic():
            for match_id in match_ids:
                try:
                    ai_match = AIMatch.objects.select_for_update().get(
                        id=match_id,
                        tenant=request.user.tenant,
                        status='suggested'
                    )
                    
                    # Accept the match
                    ai_match.status = 'accepted'
                    ai_match.reviewed_by = request.user
                    ai_match.reviewed_at = timezone.now()
                    ai_match.review_notes = notes
                    ai_match.save()
                    
                    # Update transactions
                    source_tx = ai_match.source_transaction
                    source_tx.status = 'matched'
                    source_tx.matched_transaction = ai_match.target_transaction
                    source_tx.match_confidence = ai_match.confidence_score
                    source_tx.save()
                    
                    target_tx = ai_match.target_transaction
                    target_tx.status = 'matched'
                    target_tx.matched_transaction = source_tx
                    target_tx.match_confidence = ai_match.confidence_score
                    target_tx.save()
                    
                    # Update rule success rate
                    _update_rule_success_rate(ai_match)
                    
                    accepted_count += 1
                    
                except AIMatch.DoesNotExist:
                    failed_matches.append({
                        'match_id': match_id,
                        'error': 'Match not found or not in suggested status'
                    })
        
        logger.info(f"Batch accepted {accepted_count} matches by user {request.user.id}")
        
        return Response({
            'message': f'Successfully accepted {accepted_count} matches',
            'accepted_count': accepted_count,
            'failed_matches': failed_matches
        })
        
    except Exception as e:
        logger.error(f"Error in batch accept matches: {str(e)}")
        return Response({
            'error': 'Failed to process batch accept'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def batch_reject_matches(request):
    """
    Reject multiple AI matches in batch
    """
    try:
        match_ids = request.data.get('match_ids', [])
        reason = request.data.get('reason', '')
        
        if not match_ids:
            return Response({
                'error': 'No match IDs provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        rejected_count = 0
        failed_matches = []
        
        with transaction.atomic():
            for match_id in match_ids:
                try:
                    ai_match = AIMatch.objects.select_for_update().get(
                        id=match_id,
                        tenant=request.user.tenant,
                        status='suggested'
                    )
                    
                    # Reject the match
                    ai_match.status = 'rejected'
                    ai_match.reviewed_by = request.user
                    ai_match.reviewed_at = timezone.now()
                    ai_match.review_notes = reason
                    ai_match.save()
                    
                    # Update rule success rate
                    _update_rule_success_rate(ai_match, is_success=False)
                    
                    rejected_count += 1
                    
                except AIMatch.DoesNotExist:
                    failed_matches.append({
                        'match_id': match_id,
                        'error': 'Match not found or not in suggested status'
                    })
        
        logger.info(f"Batch rejected {rejected_count} matches by user {request.user.id}")
        
        return Response({
            'message': f'Successfully rejected {rejected_count} matches',
            'rejected_count': rejected_count,
            'failed_matches': failed_matches
        })
        
    except Exception as e:
        logger.error(f"Error in batch reject matches: {str(e)}")
        return Response({
            'error': 'Failed to process batch reject'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_match_suggestions(request, transaction_id):
    """
    Get AI match suggestions for a specific transaction
    """
    try:
        transaction = Transaction.objects.get(
            id=transaction_id,
            tenant=request.user.tenant
        )
        
        # Get AI matches for this transaction
        matches = AIMatch.objects.filter(
            source_transaction=transaction,
            tenant=request.user.tenant
        ).order_by('-confidence_score')
        
        suggestions = []
        for match in matches:
            suggestions.append({
                'match_id': str(match.id),
                'target_transaction_id': str(match.target_transaction.id),
                'target_transaction': {
                    'transaction_id': match.target_transaction.transaction_id,
                    'amount': float(match.target_transaction.amount),
                    'date': match.target_transaction.transaction_date.isoformat(),
                    'description': match.target_transaction.description,
                    'account_number': match.target_transaction.account_number
                },
                'match_type': match.match_type,
                'confidence_score': match.confidence_score,
                'status': match.status,
                'similarity_scores': match.similarity_scores,
                'matching_factors': match.matching_factors,
                'created_at': match.created_at.isoformat()
            })
        
        return Response({
            'transaction_id': str(transaction_id),
            'suggestions': suggestions
        })
        
    except Transaction.DoesNotExist:
        return Response({
            'error': 'Transaction not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error getting match suggestions for {transaction_id}: {str(e)}")
        return Response({
            'error': 'Failed to get match suggestions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def _update_rule_success_rate(ai_match: AIMatch, is_success: bool = True):
    """
    Update the success rate of match rules based on user feedback
    """
    try:
        # Find the rule that was used for this match
        # This is a simplified approach - in practice, you'd track which rule was used
        rules = MatchRule.objects.filter(
            tenant=ai_match.tenant,
            is_active=True
        )
        
        for rule in rules:
            if _rule_applies_to_match(rule, ai_match):
                rule.usage_count += 1
                if is_success:
                    # Update success rate using exponential moving average
                    alpha = 0.1  # Learning rate
                    rule.success_rate = (1 - alpha) * rule.success_rate + alpha * 1.0
                else:
                    rule.success_rate = (1 - alpha) * rule.success_rate + alpha * 0.0
                
                rule.save(update_fields=['usage_count', 'success_rate'])
                break
                
    except Exception as e:
        logger.error(f"Error updating rule success rate: {str(e)}")


def _rule_applies_to_match(rule: MatchRule, ai_match: AIMatch) -> bool:
    """
    Check if a rule applies to a specific match
    """
    # Simplified logic - in practice, you'd store which rule was used
    return rule.rule_type == ai_match.match_type


def _create_override_version(job: ReconciliationJob, user: User, action: str, details: Dict[str, Any]):
    """
    Create a version snapshot when manual overrides are made
    """
    try:
        # Get next version number
        last_version = ReconciliationVersion.objects.filter(
            reconciliation_job=job
        ).order_by('-version_number').first()
        
        version_number = (last_version.version_number + 1) if last_version else 1
        
        change_summary = {
            'action': action,
            'user_id': str(user.id),
            'timestamp': timezone.now().isoformat(),
            'details': details
        }
        
        ReconciliationVersion.objects.create(
            tenant=user.tenant,
            reconciliation_job=job,
            version_number=version_number,
            description=f"Manual {action} by {user.get_full_name() or user.username}",
            change_summary=change_summary,
            snapshot_data={},  # Could include full snapshot if needed
            created_by=user
        )
        
    except Exception as e:
        logger.error(f"Error creating override version: {str(e)}")
