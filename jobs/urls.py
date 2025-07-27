from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    # Category endpoints
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    path('categories/<int:pk>/', views.CategoryDetailView.as_view(), name='category-detail'),
    
    # Job endpoints
    path('', views.JobListView.as_view(), name='job-list'),
    path('<int:pk>/', views.JobDetailView.as_view(), name='job-detail'),
    path('<int:pk>/apply/', views.job_application_view, name='job-apply'),
    path('search/', views.JobSearchView.as_view(), name='job-search'),
    path('statistics/', views.job_stats_view, name='job-statistics'),
    
    # Admin endpoints
    path('admin/jobs/', views.AdminJobListView.as_view(), name='admin-job-list'),
] 