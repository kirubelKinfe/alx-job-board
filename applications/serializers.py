from rest_framework import serializers
from .models import Application
from jobs.models import Job
from users.models import User


class ApplicationListSerializer(serializers.ModelSerializer):
    """
    Serializer for application listing
    """
    job_title = serializers.CharField(source='job.title', read_only=True)
    company = serializers.CharField(source='job.company', read_only=True)
    applicant_name = serializers.CharField(source='applicant.get_full_name', read_only=True)
    
    class Meta:
        model = Application
        fields = [
            'id', 'job', 'job_title', 'company', 'applicant_name',
            'status', 'applied_at', 'updated_at'
        ]
        read_only_fields = ['id', 'applied_at', 'updated_at']


class ApplicationDetailSerializer(serializers.ModelSerializer):
    """
    Serializer for detailed application view
    """
    job_title = serializers.CharField(source='job.title', read_only=True)
    company = serializers.CharField(source='job.company', read_only=True)
    applicant_name = serializers.CharField(source='applicant.get_full_name', read_only=True)
    applicant_email = serializers.CharField(source='applicant.email', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.get_full_name', read_only=True)
    
    class Meta:
        model = Application
        fields = [
            'id', 'job', 'job_title', 'company', 'applicant', 'applicant_name',
            'applicant_email', 'status', 'cover_letter', 'resume', 'portfolio_url',
            'linkedin_url', 'github_url', 'expected_salary', 'available_start_date',
            'is_remote_ok', 'relocation_ok', 'admin_notes', 'interview_date',
            'interview_location', 'applied_at', 'updated_at', 'reviewed_at',
            'reviewed_by', 'reviewed_by_name'
        ]
        read_only_fields = [
            'id', 'applied_at', 'updated_at', 'reviewed_at'
        ]


class ApplicationCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new applications
    """
    class Meta:
        model = Application
        fields = [
            'job', 'cover_letter', 'resume', 'portfolio_url',
            'linkedin_url', 'github_url', 'expected_salary',
            'available_start_date', 'is_remote_ok', 'relocation_ok'
        ]
    
    def validate_job(self, value):
        # Check if job is active
        if not value.is_active:
            raise serializers.ValidationError("Cannot apply to inactive job")
        
        # Check if user has already applied
        user = self.context['request'].user
        if Application.objects.filter(job=value, applicant=user).exists():
            raise serializers.ValidationError("You have already applied to this job")
        
        return value
    
    def create(self, validated_data):
        validated_data['applicant'] = self.context['request'].user
        return super().create(validated_data)


class ApplicationUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating applications (admin only for status changes)
    """
    class Meta:
        model = Application
        fields = [
            'status', 'admin_notes', 'interview_date', 'interview_location'
        ]
    
    def validate_status(self, value):
        # Only allow status changes for admin users
        user = self.context['request'].user
        if not user.is_admin and value != self.instance.status:
            raise serializers.ValidationError("Only admins can change application status")
        return value
    
    def update(self, instance, validated_data):
        # Set reviewed_by and reviewed_at for status changes
        if 'status' in validated_data and validated_data['status'] != instance.status:
            validated_data['reviewed_by'] = self.context['request'].user
            from django.utils import timezone
            validated_data['reviewed_at'] = timezone.now()
        
        return super().update(instance, validated_data)


class JobApplicationSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for applying to a specific job (job is set in view)
    """
    class Meta:
        model = Application
        fields = [
            'cover_letter', 'resume', 'portfolio_url',
            'linkedin_url', 'github_url', 'expected_salary',
            'available_start_date', 'is_remote_ok', 'relocation_ok'
        ]
    
    def create(self, validated_data):
        # The job and applicant are set in the view
        return super().create(validated_data)


class ApplicationStatusUpdateSerializer(serializers.Serializer):
    """
    Serializer for updating application status (admin only)
    """
    status = serializers.ChoiceField(choices=Application.STATUS_CHOICES)
    admin_notes = serializers.CharField(required=False, allow_blank=True)
    interview_date = serializers.DateTimeField(required=False, allow_null=True)
    interview_location = serializers.CharField(required=False, allow_blank=True) 