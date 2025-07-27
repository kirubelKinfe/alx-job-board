from rest_framework import serializers
from .models import Job, Category
from users.models import User


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for job categories
    """
    jobs_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = [
            'id', 'name', 'description', 'icon', 'color',
            'is_active', 'created_at', 'updated_at', 'jobs_count'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'jobs_count']
    
    def get_jobs_count(self, obj):
        return obj.jobs.filter(is_active=True).count()


class JobListSerializer(serializers.ModelSerializer):
    """
    Serializer for job listing (optimized for list views)
    """
    category = CategorySerializer(read_only=True)
    posted_by = serializers.StringRelatedField()
    salary_range = serializers.ReadOnlyField()
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company', 'location', 'category',
            'employment_type', 'experience_level', 'salary_range',
            'is_remote', 'is_active', 'posted_by', 'created_at',
            'views_count', 'applications_count'
        ]
        read_only_fields = ['id', 'created_at', 'views_count', 'applications_count']


class JobDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for detailed job view
    """
    category = CategorySerializer(read_only=True)
    posted_by = serializers.StringRelatedField()
    salary_range = serializers.ReadOnlyField()
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'company', 'location', 'category',
            'employment_type', 'experience_level', 'salary_min',
            'salary_max', 'salary_currency', 'is_salary_negotiable',
            'salary_range', 'description', 'requirements',
            'responsibilities', 'benefits', 'application_deadline',
            'is_remote', 'is_active', 'posted_by', 'created_at',
            'updated_at', 'views_count', 'applications_count'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at', 'views_count', 'applications_count'
        ]


class JobCreateSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.filter(is_active=True))
    class Meta:
        model = Job
        fields = [
            'title', 'company', 'location', 'category',
            'employment_type', 'experience_level', 'salary_min',
            'salary_max', 'salary_currency', 'is_salary_negotiable',
            'description', 'requirements', 'responsibilities',
            'benefits', 'application_deadline', 'is_remote', 'is_active'
        ]


class JobUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating jobs (admin only)
    """
    class Meta:
        model = Job
        fields = [
            'title', 'company', 'location', 'category',
            'employment_type', 'experience_level', 'salary_min',
            'salary_max', 'salary_currency', 'is_salary_negotiable',
            'description', 'requirements', 'responsibilities',
            'benefits', 'application_deadline', 'is_remote', 'is_active'
        ]


class JobSearchSerializer(serializers.Serializer):
    """
    Serializer for job search parameters
    """
    search = serializers.CharField(required=False, help_text="Search in title, company, or description")
    location = serializers.CharField(required=False, help_text="Filter by location")
    category = serializers.IntegerField(required=False, help_text="Filter by category ID")
    employment_type = serializers.ChoiceField(choices=Job.EMPLOYMENT_TYPE_CHOICES, required=False)
    experience_level = serializers.ChoiceField(choices=Job.EXPERIENCE_LEVEL_CHOICES, required=False)
    is_remote = serializers.BooleanField(required=False, help_text="Filter remote jobs")
    salary_min = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    salary_max = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    is_active = serializers.BooleanField(default=True, required=False) 