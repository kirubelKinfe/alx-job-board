from django.contrib import admin
from .models import Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    """
    Admin interface for Application model
    """
    list_display = ('job_title', 'applicant_name', 'company', 'status', 'applied_at', 'reviewed_by')
    list_filter = ('status', 'applied_at', 'reviewed_at', 'is_remote_ok', 'relocation_ok')
    search_fields = ('job__title', 'applicant__username', 'applicant__email', 'job__company')
    ordering = ('-applied_at',)
    readonly_fields = ('applied_at', 'updated_at')
    
    fieldsets = (
        ('Application Details', {
            'fields': ('job', 'applicant', 'status', 'cover_letter', 'resume')
        }),
        ('Additional Information', {
            'fields': ('portfolio_url', 'linkedin_url', 'github_url', 'expected_salary', 'available_start_date', 'is_remote_ok', 'relocation_ok')
        }),
        ('Admin Review', {
            'fields': ('admin_notes', 'interview_date', 'interview_location', 'reviewed_by', 'reviewed_at')
        }),
        ('Timestamps', {
            'fields': ('applied_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def job_title(self, obj):
        return obj.job.title
    job_title.short_description = 'Job Title'
    
    def applicant_name(self, obj):
        return obj.applicant.get_full_name() or obj.applicant.username
    applicant_name.short_description = 'Applicant'
    
    def company(self, obj):
        return obj.job.company
    company.short_description = 'Company'
    
    def get_queryset(self, request):
        """
        Optimize queryset with related fields
        """
        return super().get_queryset(request).select_related('job', 'applicant', 'reviewed_by')
    
    def save_model(self, request, obj, form, change):
        """
        Set reviewed_by and reviewed_at for status changes
        """
        if change and 'status' in form.changed_data:
            obj.reviewed_by = request.user
            from django.utils import timezone
            obj.reviewed_at = timezone.now()
        super().save_model(request, obj, form, change)
