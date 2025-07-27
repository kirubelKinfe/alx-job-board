from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Job, Category

User = get_user_model()


class CategoryModelTest(TestCase):
    """Test cases for Category model"""
    
    def setUp(self):
        self.category_data = {
            'name': 'Software Development',
            'description': 'Programming and software development jobs',
            'icon': 'code',
            'color': '#007bff'
        }
    
    def test_create_category(self):
        """Test creating a job category"""
        category = Category.objects.create(**self.category_data)
        self.assertEqual(category.name, 'Software Development')
        self.assertTrue(category.is_active)
        self.assertEqual(str(category), 'Software Development')
    
    def test_category_ordering(self):
        """Test category ordering by name"""
        Category.objects.create(name='Zebra Category')
        Category.objects.create(name='Alpha Category')
        categories = Category.objects.all()
        self.assertEqual(categories[0].name, 'Alpha Category')


class JobModelTest(TestCase):
    """Test cases for Job model"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            role='admin'
        )
        self.category = Category.objects.create(
            name='Software Development',
            description='Programming jobs'
        )
        self.job_data = {
            'title': 'Python Developer',
            'company': 'TechCorp',
            'location': 'Remote',
            'category': self.category,
            'employment_type': 'full-time',
            'experience_level': 'mid',
            'description': 'We are looking for a Python developer.',
            'requirements': 'Python, Django, PostgreSQL',
            'responsibilities': 'Develop web applications',
            'salary_min': 70000,
            'salary_max': 90000,
            'posted_by': self.user
        }
    
    def test_create_job(self):
        """Test creating a job posting"""
        job = Job.objects.create(**self.job_data)
        self.assertEqual(job.title, 'Python Developer')
        self.assertEqual(job.company, 'TechCorp')
        self.assertTrue(job.is_active)
        self.assertEqual(str(job), 'Python Developer at TechCorp')
    
    def test_salary_range_property(self):
        """Test salary range property"""
        job = Job.objects.create(**self.job_data)
        expected_range = 'USD 70,000 - 90,000'
        self.assertEqual(job.salary_range, expected_range)
    
    def test_increment_views(self):
        """Test incrementing job views"""
        job = Job.objects.create(**self.job_data)
        initial_views = job.views_count
        job.increment_views()
        self.assertEqual(job.views_count, initial_views + 1)
    
    def test_increment_applications(self):
        """Test incrementing job applications count"""
        job = Job.objects.create(**self.job_data)
        initial_count = job.applications_count
        job.increment_applications()
        self.assertEqual(job.applications_count, initial_count + 1)


class JobAPITest(APITestCase):
    """Test cases for Job API endpoints"""
    
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            role='admin'
        )
        self.regular_user = User.objects.create_user(
            username='user',
            email='user@example.com',
            password='userpass123'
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
        
        self.jobs_url = reverse('jobs:job-list')
        self.job_detail_url = reverse('jobs:job-detail', kwargs={'pk': self.job.pk})
        self.categories_url = reverse('jobs:category-list')
    
    def test_list_jobs_anonymous(self):
        """Test listing jobs as anonymous user"""
        response = self.client.get(self.jobs_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_get_job_detail_anonymous(self):
        """Test getting job details as anonymous user"""
        response = self.client.get(self.job_detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Python Developer')
    
    def test_create_job_as_admin(self):
        """Test creating job as admin user"""
        # Authenticate as admin
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        job_data = {
            'title': 'Django Developer',
            'company': 'WebCorp',
            'location': 'San Francisco',
            'category': self.category.pk,
            'employment_type': 'full-time',
            'experience_level': 'senior',
            'description': 'Django expert needed.',
            'requirements': 'Django, Python, REST APIs',
            'responsibilities': 'Build web applications',
            'salary_min': 80000,
            'salary_max': 120000
        }
        
        response = self.client.post(self.jobs_url, job_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'Django Developer')
    
    def test_create_job_as_regular_user_forbidden(self):
        """Test that regular users cannot create jobs"""
        # Authenticate as regular user
        refresh = RefreshToken.for_user(self.regular_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        job_data = {
            'title': 'Django Developer',
            'company': 'WebCorp',
            'location': 'Remote',
            'category': self.category.pk,
            'employment_type': 'full-time',
            'experience_level': 'mid',
            'description': 'Django expert needed.',
            'requirements': 'Django, Python',
            'responsibilities': 'Build web apps'
        }
        
        response = self.client.post(self.jobs_url, job_data)
        # Should return 403 due to permission denied in view
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_update_job_as_admin(self):
        """Test updating job as admin user"""
        # Authenticate as admin
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        update_data = {'title': 'Senior Python Developer'}
        response = self.client.patch(self.job_detail_url, update_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Senior Python Developer')
    
    def test_delete_job_as_admin(self):
        """Test deleting job as admin user"""
        # Authenticate as admin
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        response = self.client.delete(self.job_detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
    
    def test_job_search(self):
        """Test job search functionality"""
        search_url = reverse('jobs:job-search')
        
        # Search by title
        response = self.client.get(search_url, {'search': 'Python'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        
        # Search by company
        response = self.client.get(search_url, {'search': 'TechCorp'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_job_filtering(self):
        """Test job filtering by various parameters"""
        # Filter by category
        response = self.client.get(self.jobs_url, {'category': self.category.pk})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        
        # Filter by employment type
        response = self.client.get(self.jobs_url, {'employment_type': 'full-time'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_job_stats(self):
        """Test job statistics endpoint"""
        stats_url = reverse('jobs:job-stats')
        response = self.client.get(stats_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_jobs', response.data)
        self.assertIn('categories', response.data)


class CategoryAPITest(APITestCase):
    """Test cases for Category API endpoints"""
    
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='adminpass123',
            role='admin'
        )
        self.category = Category.objects.create(
            name='Software Development',
            description='Programming jobs'
        )
        self.categories_url = reverse('jobs:category-list')
        self.category_detail_url = reverse('jobs:category-detail', kwargs={'pk': self.category.pk})
    
    def test_list_categories_anonymous(self):
        """Test listing categories as anonymous user"""
        response = self.client.get(self.categories_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_create_category_as_admin(self):
        """Test creating category as admin user"""
        # Authenticate as admin
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        category_data = {
            'name': 'Data Science',
            'description': 'Data science and analytics jobs',
            'icon': 'chart',
            'color': '#28a745'
        }
        
        response = self.client.post(self.categories_url, category_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], 'Data Science')