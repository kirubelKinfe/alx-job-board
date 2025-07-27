from django.urls import path
from . import views

app_name = 'applications'

urlpatterns = [
    # Application endpoints
    path('', views.ApplicationListView.as_view(), name='application-list'),
    path('<int:pk>/', views.ApplicationDetailView.as_view(), name='application-detail'),
    path('create/', views.ApplicationCreateView.as_view(), name='application-create'),
    path('my-applications/', views.UserApplicationListView.as_view(), name='user-applications'),
    path('stats/', views.application_stats_view, name='application-stats'),
    
    # Admin endpoints
    path('admin/', views.AdminApplicationListView.as_view(), name='admin-application-list'),
    path('admin/<int:pk>/', views.AdminApplicationDetailView.as_view(), name='admin-application-detail'),
    path('admin/<int:pk>/status/', views.update_application_status, name='update-application-status'),
] 