from django.core.management.base import BaseCommand
from jobs.models import Category, Job
from users.models import User


class Command(BaseCommand):
    help = 'Create sample categories and jobs for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create sample categories
        categories_data = [
            {
                'name': 'Software Development',
                'description': 'Software development and programming jobs',
                'icon': 'code',
                'color': '#007bff',
                'is_active': True
            },
            {
                'name': 'Data Science',
                'description': 'Data analysis, machine learning, and AI jobs',
                'icon': 'chart-line',
                'color': '#28a745',
                'is_active': True
            },
            {
                'name': 'Design',
                'description': 'UI/UX design and graphic design jobs',
                'icon': 'palette',
                'color': '#ffc107',
                'is_active': True
            },
            {
                'name': 'Marketing',
                'description': 'Digital marketing and advertising jobs',
                'icon': 'bullhorn',
                'color': '#dc3545',
                'is_active': True
            },
            {
                'name': 'Sales',
                'description': 'Sales and business development jobs',
                'icon': 'handshake',
                'color': '#6f42c1',
                'is_active': True
            },
            {
                'name': 'Customer Support',
                'description': 'Customer service and support jobs',
                'icon': 'headset',
                'color': '#17a2b8',
                'is_active': True
            },
            {
                'name': 'Product Management',
                'description': 'Product management and strategy jobs',
                'icon': 'tasks',
                'color': '#fd7e14',
                'is_active': True
            },
            {
                'name': 'DevOps',
                'description': 'DevOps and infrastructure jobs',
                'icon': 'server',
                'color': '#6c757d',
                'is_active': True
            }
        ]
        
        created_categories = []
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            created_categories.append(category)
            if created:
                self.stdout.write(f'Created category: {category.name}')
            else:
                self.stdout.write(f'Category already exists: {category.name}')
        
        # Create sample jobs if admin user exists
        try:
            admin_user = User.objects.get(username='admin')
            
            sample_jobs = [
                {
                    'title': 'Senior Python Developer',
                    'company': 'TechCorp',
                    'location': 'Addis Ababa',
                    'category': created_categories[0],  # Software Development
                    'employment_type': 'full-time',
                    'experience_level': 'senior',
                    'description': 'We are looking for an experienced Python developer to join our team.',
                    'requirements': 'Python, Django, PostgreSQL, 5+ years experience',
                    'responsibilities': 'Develop and maintain web applications, mentor junior developers',
                    'benefits': 'Competitive salary, health insurance, remote work options',
                    'salary_min': 80000,
                    'salary_max': 120000,
                    'is_remote': True,
                    'is_active': True
                },
                {
                    'title': 'Data Scientist',
                    'company': 'DataTech',
                    'location': 'Nairobi',
                    'category': created_categories[1],  # Data Science
                    'employment_type': 'full-time',
                    'experience_level': 'mid',
                    'description': 'Join our data science team to build ML models.',
                    'requirements': 'Python, TensorFlow, SQL, 3+ years experience',
                    'responsibilities': 'Build ML models, analyze data, create reports',
                    'benefits': 'Flexible hours, learning budget, great team',
                    'salary_min': 70000,
                    'salary_max': 100000,
                    'is_remote': False,
                    'is_active': True
                },
                {
                    'title': 'UI/UX Designer',
                    'company': 'DesignStudio',
                    'location': 'Lagos',
                    'category': created_categories[2],  # Design
                    'employment_type': 'contract',
                    'experience_level': 'mid',
                    'description': 'Create beautiful and functional user interfaces.',
                    'requirements': 'Figma, Adobe Creative Suite, 2+ years experience',
                    'responsibilities': 'Design user interfaces, conduct user research',
                    'benefits': 'Creative freedom, portfolio building, remote work',
                    'salary_min': 50000,
                    'salary_max': 80000,
                    'is_remote': True,
                    'is_active': True
                }
            ]
            
            for job_data in sample_jobs:
                job, created = Job.objects.get_or_create(
                    title=job_data['title'],
                    company=job_data['company'],
                    defaults={**job_data, 'posted_by': admin_user}
                )
                if created:
                    self.stdout.write(f'Created job: {job.title} at {job.company}')
                else:
                    self.stdout.write(f'Job already exists: {job.title} at {job.company}')
                    
        except User.DoesNotExist:
            self.stdout.write('Admin user not found. Skipping job creation.')
        
        self.stdout.write(
            self.style.SUCCESS('Successfully created sample data!')
        ) 