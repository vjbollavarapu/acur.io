"""
Waitlist functionality tests for the Acurio backend.
"""
import pytest
from django.urls import reverse
from rest_framework import status
from waitlist.models import WaitlistEntry
from tests.factories import WaitlistEntryFactory


@pytest.mark.django_db
class TestWaitlistModel:
    """Test WaitlistEntry model functionality."""
    
    def test_waitlist_entry_creation(self):
        """Test waitlist entry creation."""
        entry = WaitlistEntryFactory()
        assert entry.email is not None
        assert entry.first_name is not None
        assert entry.last_name is not None
        assert entry.status == 'pending'
        assert entry.position is not None
    
    def test_waitlist_entry_str_representation(self):
        """Test waitlist entry string representation."""
        entry = WaitlistEntryFactory(email='test@example.com')
        assert str(entry) == 'test@example.com'
    
    def test_waitlist_position_assignment(self):
        """Test that waitlist positions are assigned correctly."""
        # Create multiple entries
        entry1 = WaitlistEntryFactory()
        entry2 = WaitlistEntryFactory()
        entry3 = WaitlistEntryFactory()
        
        # Check that positions are assigned
        assert entry1.position is not None
        assert entry2.position is not None
        assert entry3.position is not None
        
        # Check that positions are unique
        positions = [entry1.position, entry2.position, entry3.position]
        assert len(set(positions)) == 3


@pytest.mark.django_db
class TestWaitlistAPI:
    """Test waitlist API endpoints."""
    
    def test_waitlist_join(self, api_client):
        """Test waitlist join endpoint."""
        url = reverse('waitlist:join')
        data = {
            'email': 'newuser@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'company': 'Test Company'
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        assert WaitlistEntry.objects.filter(email='newuser@example.com').exists()
    
    def test_waitlist_join_duplicate_email(self, api_client):
        """Test waitlist join with duplicate email."""
        # Create existing entry
        WaitlistEntryFactory(email='existing@example.com')
        
        url = reverse('waitlist:join')
        data = {
            'email': 'existing@example.com',
            'first_name': 'Jane',
            'last_name': 'Smith',
            'company': 'Another Company'
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_waitlist_join_invalid_email(self, api_client):
        """Test waitlist join with invalid email."""
        url = reverse('waitlist:join')
        data = {
            'email': 'invalid-email',
            'first_name': 'John',
            'last_name': 'Doe'
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_waitlist_join_missing_required_fields(self, api_client):
        """Test waitlist join with missing required fields."""
        url = reverse('waitlist:join')
        data = {
            'email': 'test@example.com'
            # Missing first_name and last_name
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_waitlist_stats(self, api_client):
        """Test waitlist statistics endpoint."""
        # Create test entries
        WaitlistEntryFactory.create_batch(5, status='pending')
        WaitlistEntryFactory.create_batch(3, status='approved')
        WaitlistEntryFactory.create_batch(2, status='rejected')
        
        url = reverse('waitlist:stats')
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert 'total_signups' in response.data
        assert 'pending_count' in response.data
        assert 'approved_count' in response.data
        assert 'rejected_count' in response.data
        
        assert response.data['total_signups'] == 10
        assert response.data['pending_count'] == 5
        assert response.data['approved_count'] == 3
        assert response.data['rejected_count'] == 2
    
    def test_waitlist_stats_empty(self, api_client):
        """Test waitlist statistics with no entries."""
        url = reverse('waitlist:stats')
        response = api_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['total_signups'] == 0
        assert response.data['pending_count'] == 0
        assert response.data['approved_count'] == 0
        assert response.data['rejected_count'] == 0


@pytest.mark.django_db
class TestWaitlistAdmin:
    """Test waitlist admin functionality."""
    
    def test_waitlist_entry_list(self, authenticated_client):
        """Test waitlist entry list for admin."""
        # Create test entries
        WaitlistEntryFactory.create_batch(3)
        
        url = reverse('waitlist:admin_list')
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 3
    
    def test_waitlist_entry_detail(self, authenticated_client):
        """Test waitlist entry detail for admin."""
        entry = WaitlistEntryFactory()
        
        url = reverse('waitlist:admin_detail', kwargs={'pk': entry.pk})
        response = authenticated_client.get(url)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['email'] == entry.email
    
    def test_waitlist_entry_status_update(self, authenticated_client):
        """Test waitlist entry status update."""
        entry = WaitlistEntryFactory(status='pending')
        
        url = reverse('waitlist:admin_detail', kwargs={'pk': entry.pk})
        data = {'status': 'approved'}
        
        response = authenticated_client.patch(url, data)
        assert response.status_code == status.HTTP_200_OK
        
        entry.refresh_from_db()
        assert entry.status == 'approved'
    
    def test_waitlist_entry_deletion(self, authenticated_client):
        """Test waitlist entry deletion."""
        entry = WaitlistEntryFactory()
        
        url = reverse('waitlist:admin_detail', kwargs={'pk': entry.pk})
        response = authenticated_client.delete(url)
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not WaitlistEntry.objects.filter(pk=entry.pk).exists()


@pytest.mark.django_db
class TestWaitlistBusinessLogic:
    """Test waitlist business logic."""
    
    def test_waitlist_position_calculation(self):
        """Test waitlist position calculation."""
        # Create entries with different statuses
        entry1 = WaitlistEntryFactory(status='pending')
        entry2 = WaitlistEntryFactory(status='pending')
        entry3 = WaitlistEntryFactory(status='approved')
        entry4 = WaitlistEntryFactory(status='pending')
        
        # Only pending entries should count for position
        pending_entries = WaitlistEntry.objects.filter(status='pending').order_by('created_at')
        assert pending_entries.count() == 3
        
        # Check that positions are sequential
        positions = [entry.position for entry in pending_entries]
        assert positions == sorted(positions)
    
    def test_waitlist_source_tracking(self, api_client):
        """Test waitlist source tracking."""
        url = reverse('waitlist:join')
        data = {
            'email': 'source@example.com',
            'first_name': 'Source',
            'last_name': 'Test',
            'source': 'social_media'
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        
        entry = WaitlistEntry.objects.get(email='source@example.com')
        assert entry.source == 'social_media'
    
    def test_waitlist_company_tracking(self, api_client):
        """Test waitlist company tracking."""
        url = reverse('waitlist:join')
        data = {
            'email': 'company@example.com',
            'first_name': 'Company',
            'last_name': 'User',
            'company': 'Test Corp'
        }
        
        response = api_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        
        entry = WaitlistEntry.objects.get(email='company@example.com')
        assert entry.company == 'Test Corp'
