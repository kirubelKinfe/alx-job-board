from rest_framework import status, generics, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .models import Job, Category
from .serializers import (
    CategorySerializer, JobListSerializer, JobDetailSerializer,
    JobCreateSerializer, JobUpdateSerializer, JobSearchSerializer
)
from applications.models import Application
from django.db import models


class CategoryListView(generics.ListCreateAPIView):
    """
    List and create job categories
    """
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def get_queryset(self):
        # Only admins can create categories
        if getattr(self, 'swagger_fake_view', False):
            return Category.objects.none()
        if self.request.method == 'POST' and not self.request.user.is_admin:
            return Category.objects.none()
        return super().get_queryset()


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, and delete job categories
    """
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]  # Allow anyone to view categories
    
    def get_permissions(self):
        """
        Allow anyone to view (GET), but require admin for modifications
        """
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        # For GET requests, return all active categories
        if self.request.method == 'GET':
            return Category.objects.filter(is_active=True)
        
        # For modifications, only admins
        if getattr(self, 'swagger_fake_view', False):
            return Category.objects.none()
        if not self.request.user.is_admin:
            return Category.objects.none()
        return super().get_queryset()


class JobListView(generics.ListCreateAPIView):
    """
    List and create jobs with advanced filtering
    """
    serializer_class = JobListSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'employment_type', 'experience_level', 'is_remote', 'is_active']
    search_fields = ['title', 'company', 'description', 'location']
    ordering_fields = ['created_at', 'salary_min', 'salary_max', 'views_count', 'applications_count']
    ordering = ['-created_at']
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return JobCreateSerializer
        return JobListSerializer
    
    def get_queryset(self):
        queryset = Job.objects.filter(is_active=True)
        
        # Apply additional filters
        search = self.request.query_params.get('search', None)
        location = self.request.query_params.get('location', None)
        salary_min = self.request.query_params.get('salary_min', None)
        salary_max = self.request.query_params.get('salary_max', None)
        
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(company__icontains=search) |
                Q(description__icontains=search)
            )
        
        if location:
            queryset = queryset.filter(location__icontains=location)
        
        if salary_min:
            try:
                salary_min = int(salary_min)
                queryset = queryset.filter(salary_min__gte=salary_min)
            except (ValueError, TypeError):
                pass
        
        if salary_max:
            try:
                salary_max = int(salary_max)
                queryset = queryset.filter(salary_max__lte=salary_max)
            except (ValueError, TypeError):
                pass
        
        return queryset
    
    def perform_create(self, serializer):
        # Only admins can create jobs
        if not self.request.user.is_admin:
            raise PermissionDenied("Only admins can create jobs")
        serializer.save(posted_by=self.request.user)


class JobDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, and delete jobs
    """
    queryset = Job.objects.all()
    serializer_class = JobDetailSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return JobUpdateSerializer
        return JobDetailSerializer
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # Increment view count
        instance.increment_views()
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Job.objects.none()
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            # Only admins can modify jobs
            if not self.request.user.is_admin:
                return Job.objects.none()
        return super().get_queryset()


class JobSearchView(generics.ListAPIView):
    """
    Advanced job search with multiple filters
    """
    serializer_class = JobListSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        queryset = Job.objects.filter(is_active=True)
        
        # Get search parameters
        search = self.request.query_params.get('search', None)
        location = self.request.query_params.get('location', None)
        category_id = self.request.query_params.get('category', None)
        employment_type = self.request.query_params.get('employment_type', None)
        experience_level = self.request.query_params.get('experience_level', None)
        is_remote = self.request.query_params.get('is_remote', None)
        salary_min = self.request.query_params.get('salary_min', None)
        salary_max = self.request.query_params.get('salary_max', None)
        
        # Apply filters
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) |
                Q(company__icontains=search) |
                Q(description__icontains=search) |
                Q(requirements__icontains=search)
            )
        
        if location:
            queryset = queryset.filter(location__icontains=location)
        
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        
        if employment_type:
            queryset = queryset.filter(employment_type=employment_type)
        
        if experience_level:
            queryset = queryset.filter(experience_level=experience_level)
        
        if is_remote is not None:
            queryset = queryset.filter(is_remote=is_remote.lower() == 'true')
        
        if salary_min:
            queryset = queryset.filter(salary_min__gte=salary_min)
        
        if salary_max:
            queryset = queryset.filter(salary_max__lte=salary_max)
        
        return queryset.order_by('-created_at')


class AdminJobListView(generics.ListAPIView):
    """
    Admin view for all jobs (including inactive)
    """
    queryset = Job.objects.all()
    serializer_class = JobListSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'employment_type', 'experience_level', 'is_remote', 'is_active']
    search_fields = ['title', 'company', 'description', 'location']
    ordering_fields = ['created_at', 'salary_min', 'salary_max', 'views_count', 'applications_count']
    ordering = ['-created_at']
    
    def get_queryset(self):
        # Only admins can access this view
        if getattr(self, 'swagger_fake_view', False):
            return Job.objects.none()
        if not self.request.user.is_admin:
            return Job.objects.none()
        return super().get_queryset()


@swagger_auto_schema(
    method='get',
    operation_description="Get comprehensive job statistics including total jobs, remote jobs, and top categories",
    responses={
        200: openapi.Response(
            description="Job statistics",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'total_jobs': openapi.Schema(type=openapi.TYPE_INTEGER, description='Total number of active jobs'),
                    'remote_jobs': openapi.Schema(type=openapi.TYPE_INTEGER, description='Number of remote jobs'),
                    'categories': openapi.Schema(type=openapi.TYPE_INTEGER, description='Number of active categories'),
                    'top_categories': openapi.Schema(
                        type=openapi.TYPE_ARRAY,
                        items=openapi.Schema(type=openapi.TYPE_OBJECT),
                        description='Top 5 categories by job count'
                    )
                }
            )
        )
    }
)
@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def job_stats_view(request):
    """
    Get job statistics
    """
    total_jobs = Job.objects.filter(is_active=True).count()
    remote_jobs = Job.objects.filter(is_active=True, is_remote=True).count()
    categories = Category.objects.filter(is_active=True).count()
    
    # Get top categories by job count
    top_categories = Category.objects.filter(
        is_active=True, jobs__is_active=True
    ).annotate(
        job_count=models.Count('jobs')
    ).order_by('-job_count')[:5]
    
    return Response({
        'total_jobs': total_jobs,
        'remote_jobs': remote_jobs,
        'categories': categories,
        'top_categories': CategorySerializer(top_categories, many=True).data
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def job_application_view(request, pk):
    """
    Apply for a specific job
    """
    try:
        job = get_object_or_404(Job, pk=pk, is_active=True)
        
        # Check if user already applied for this job
        if Application.objects.filter(job=job, applicant=request.user).exists():
            return Response(
                {'error': 'You have already applied for this job'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create application directly
        application = Application.objects.create(
            job=job,
            applicant=request.user,
            cover_letter=request.data.get('cover_letter', ''),
            expected_salary=request.data.get('expected_salary'),
            available_start_date=request.data.get('available_start_date'),
            is_remote_ok=request.data.get('is_remote_ok', False),
            relocation_ok=request.data.get('relocation_ok', False),
            portfolio_url=request.data.get('portfolio_url', ''),
            linkedin_url=request.data.get('linkedin_url', ''),
            github_url=request.data.get('github_url', ''),
            resume=request.data.get('resume', '')
        )
        
        return Response({
            'id': application.id,
            'message': 'Application submitted successfully',
            'job_title': job.title,
            'cover_letter': application.cover_letter,
            'expected_salary': str(application.expected_salary) if application.expected_salary else None,
            'applied_at': application.applied_at.isoformat(),
            'status': application.status
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response(
            {'error': f'Application failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
