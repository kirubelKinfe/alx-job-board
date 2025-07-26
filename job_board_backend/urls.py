"""
URL configuration for job_board_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework import permissions
from .views import custom_swagger_ui, custom_redoc_view, manual_schema_view
from .complete_api_schema import complete_api_schema_view

# Health check endpoint
def health_check(request):
    return JsonResponse({
        "status": "healthy",
        "message": "Job Board Backend is running"
    })

# Simple test endpoint
def test_endpoint(request):
    return JsonResponse({
        "message": "Django is working!",
        "timestamp": "2025-01-15T10:00:00Z"
    })

# Schema view configuration
schema_view = get_schema_view(
    openapi.Info(
        title="Job Board API",
        default_version='v1',
        description="A comprehensive job board backend API with job posting, user management, and application tracking features.",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="contact@jobboard.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
    patterns=[],
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health_check, name='health_check'),
    path("test/", test_endpoint, name='test_endpoint'),
    
    # API endpoints
    path("api/auth/", include('users.urls')),
    path("api/jobs/", include('jobs.urls')),
    path("api/applications/", include('applications.urls')),
    
    # JWT token refresh
    path("api/auth/refresh/", TokenRefreshView.as_view(), name='token_refresh'),
    
    # API documentation
    path("api/docs/", custom_swagger_ui, name='schema-swagger-ui'),
    path("api/redoc/", custom_redoc_view, name='schema-redoc'),
    path("api/schema/", complete_api_schema_view, name='schema-json'),
    path("api/schema/complete/", complete_api_schema_view, name='complete-schema-json'),
]

# Serve static and media files
# Always serve static files for Vercel deployment
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
