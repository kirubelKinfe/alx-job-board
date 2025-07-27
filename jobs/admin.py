from django.contrib import admin
from .models import Job, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Admin interface for Category model
    """
    list_display = ('name', 'description', 'is_active', 'created_at', 'jobs_count')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('name',)
    
    def jobs_count(self, obj):
        return obj.jobs.filter(is_active=True).count()
    jobs_count.short_description = 'Active Jobs'


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    """
    Admin interface for Job model
    """
    list_display = ('title', 'company', 'location', 'category', 'employment_type', 'experience_level', 'is_active', 'posted_by', 'created_at')
    list_filter = ('category', 'employment_type', 'experience_level', 'is_active', 'is_remote', 'created_at')
    search_fields = ('title', 'company', 'description', 'location')
    ordering = ('-created_at',)
    readonly_fields = ('views_count', 'applications_count', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'company', 'location', 'category', 'posted_by')
        }),
        ('Job Details', {
            'fields': ('employment_type', 'experience_level', 'description', 'requirements', 'responsibilities', 'benefits')
        }),
        ('Salary Information', {
            'fields': ('salary_min', 'salary_max', 'salary_currency', 'is_salary_negotiable')
        }),
        ('Application Details', {
            'fields': ('application_deadline', 'is_remote', 'is_active')
        }),
        ('Statistics', {
            'fields': ('views_count', 'applications_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """
        Optimize queryset with related fields
        """
        return super().get_queryset(request).select_related('category', 'posted_by')
    
    def save_model(self, request, obj, form, change):
        """
        Set posted_by to current user if not set
        """
        if not change:  # New object
            obj.posted_by = request.user
        super().save_model(request, obj, form, change)
