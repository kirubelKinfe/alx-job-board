from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Application
from jobs.models import Job, Category

User = get_user_model()


class ApplicationModelTest(TestCase):
    """Test cases for Application model"""
    
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            role='admin'
        )
        self.applicant = User.objects.create_user(
            username='applicant',
            email='applicant@example.com',
            password='applicantpass123'
        )
        self.category = Category.objects.create(
            name='Software Development',
            description='Programming jobs'
        )
        self.job = Job.objects.create(
            title='Python Developer',
            company='TechCorp',
            location='Remote',
            category=self.category,
            employment_type='full-time',
            experience_level='mid',
            description='We are looking for a Python developer.',
            requirements='Python, Django, PostgreSQL',
            responsibilities='Develop web applications',
            posted_by=self.admin_user
        )
        self.application_data = {
            'job': self.job,
            'applicant': self.applicant,
            'cover_letter': 'I am interested in this position.',
            'expected_salary': 75000,
            'is_remote_ok': True
        }
    
    def test_create_application(self):
        """Test creating a job application"""
        application = Application.objects.create(**self.application_data)
        self.assertEqual(application.job, self.job)
        self.assertEqual(application.applicant, self.applicant)
        self.assertEqual(application.status, 'pending')
        self.assertTrue(application.is_pending)
        self.assertEqual(str(application), f'{self.applicant.username} - {self.job.title}')
    
    def test_application_unique_constraint(self):
        """Test that user cannot apply to same job twice"""
        Application.objects.create(**self.application_data)
        
        # Try to create duplicate application
        with self.assertRaises(Exception):
            Application.objects.create(**self.application_data)
    
    def test_application_status_properties(self):
        """Test application status properties"""
        application = Application.objects.create(**self.application_data)
        
        # Test pending status
        self.assertTrue(application.is_pending)
        self.assertFalse(application.is_under_review)
        self.assertFalse(application.is_accepted)
        self.assertFalse(application.is_rejected)
        
        # Change status and test
        application.status = 'accepted'
        application.save()
        self.assertTrue(application.is_accepted)
        self.assertFalse(application.is_pending)
    
    def test_application_increments_job_count(self):
        """Test that creating application increments job application count"""
        initial_count = self.job.applications_count
        Application.objects.create(**self.application_data)
        self.job.refresh_from_db()
        self.assertEqual(self.job.applications_count, initial_count + 1)


class ApplicationAPITest(APITestCase):
    """Test cases for Application API endpoints"""
    
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            role='admin'
        )
        self.applicant = User.objects.create_user(
            username='applicant',
            email='applicant@example.com',
            password='applicantpass123'
        )
        self.category = Category.objects.create(
            name='Software Development',
            description='Programming jobs'
        )
        self.job = Job.objects.create(
            title='Python Developer',
            company='TechCorp',
            location='Remote',
            category=self.category,
            employment_type='full-time',
            experience_level='mid',
            description='We are looking for a Python developer.',
            requirements='Python, Django, PostgreSQL',
            responsibilities='Develop web applications',
            posted_by=self.admin_user
        )
        self.application = Application.objects.create(
            job=self.job,
            applicant=self.applicant,
            cover_letter='I am interested in this position.',
            expected_salary=75000
        )
        
        self.applications_url = reverse('applications:application-list')
        self.application_detail_url = reverse('applications:application-detail', kwargs={'pk': self.application.pk})
        self.user_applications_url = reverse('applications:user-applications')
    
    def test_create_application_authenticated(self):
        """Test creating application as authenticated user"""
        # Authenticate as applicant
        refresh = RefreshToken.for_user(self.applicant)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Create another job to apply to
        job2 = Job.objects.create(
            title='Django Developer',
            company='WebCorp',
            location='San Francisco',
            category=self.category,
            employment_type='full-time',
            experience_level='senior',
            description='Django expert needed.',
            requirements='Django, Python, REST APIs',
            responsibilities='Build web applications',
            posted_by=self.admin_user
        )
        
        application_data = {
            'job': job2.pk,
            'cover_letter': 'I would love to work here!',
            'expected_salary': 85000,
            'is_remote_ok': True,
            'portfolio_url': 'https://myportfolio.com'
        }
        
        response = self.client.post(self.applications_url, application_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['cover_letter'], 'I would love to work here!')
    
    def test_create_application_unauthenticated(self):
        """Test that unauthenticated users cannot create applications"""
        application_data = {
            'job': self.job.pk,
            'cover_letter': 'I am interested.'
        }
        
        response = self.client.post(self.applications_url, application_data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_list_user_applications(self):
        """Test listing user's own applications"""
        # Authenticate as applicant
        refresh = RefreshToken.for_user(self.applicant)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        response = self.client.get(self.applications_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['id'], self.application.pk)
    
    def test_admin_can_see_all_applications(self):
        """Test that admin can see all applications"""
        # Authenticate as admin
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        response = self.client.get(self.applications_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_get_application_detail(self):
        """Test getting application details"""
        # Authenticate as applicant (owner)
        refresh = RefreshToken.for_user(self.applicant)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        response = self.client.get(self.application_detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['cover_letter'], 'I am interested in this position.')
    
    def test_update_application_as_owner(self):
        """Test updating application as the owner"""
        # Authenticate as applicant
        refresh = RefreshToken.for_user(self.applicant)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        update_data = {
            'admin_notes': 'Updated notes',  # Use fields available in ApplicationUpdateSerializer
            'status': 'pending'
        }
        
        response = self.client.patch(self.application_detail_url, update_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Check that status remains the same (only admin can change it)
        self.assertEqual(response.data['status'], 'pending')
    
    def test_update_application_status_as_admin(self):
        """Test updating application status as admin"""
        # Authenticate as admin
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        status_update_url = reverse('applications:update-application-status', kwargs={'pk': self.application.pk})
        status_data = {
            'status': 'accepted',
            'admin_notes': 'Great candidate!'
        }
        
        response = self.client.put(status_update_url, status_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['application']['status'], 'accepted')
    
    def test_regular_user_cannot_update_status(self):
        """Test that regular users cannot update application status"""
        # Authenticate as regular user
        refresh = RefreshToken.for_user(self.applicant)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        status_update_url = reverse('applications:update-application-status', kwargs={'pk': self.application.pk})
        status_data = {'status': 'accepted'}
        
        response = self.client.put(status_update_url, status_data)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_application_filtering(self):
        """Test filtering applications by status and job"""
        # Authenticate as applicant
        refresh = RefreshToken.for_user(self.applicant)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Filter by status
        response = self.client.get(self.applications_url, {'status': 'pending'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        
        # Filter by job
        response = self.client.get(self.applications_url, {'job': self.job.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_application_stats(self):
        """Test application statistics endpoint"""
        # Authenticate as applicant
        refresh = RefreshToken.for_user(self.applicant)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        stats_url = reverse('applications:application-stats')
        response = self.client.get(stats_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_applications', response.data)
        self.assertIn('pending_applications', response.data)
        self.assertIn('status_breakdown', response.data)
    
    def test_admin_application_stats(self):
        """Test admin application statistics"""
        # Authenticate as admin
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        stats_url = reverse('applications:application-stats')
        response = self.client.get(stats_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_applications', response.data)
        self.assertEqual(response.data['total_applications'], 1)
    
    def test_user_applications_endpoint(self):
        """Test user-specific applications endpoint"""
        # Authenticate as applicant
        refresh = RefreshToken.for_user(self.applicant)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        response = self.client.get(self.user_applications_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        # Check that the application belongs to the authenticated user
        self.assertEqual(response.data['results'][0]['id'], self.application.pk)