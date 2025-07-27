from rest_framework import status, generics, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Application
from .serializers import (
    ApplicationListSerializer, ApplicationDetailSerializer,
    ApplicationCreateSerializer, ApplicationUpdateSerializer,
    ApplicationStatusUpdateSerializer
)


class ApplicationListView(generics.ListCreateAPIView):
    """
    List and create job applications
    """
    serializer_class = ApplicationListSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'job']
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Application.objects.none()
        user = self.request.user
        if user.is_admin:
            # Admins can see all applications
            return Application.objects.all()
        else:
            # Users can only see their own applications
            return Application.objects.filter(applicant=user)
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            from .serializers import ApplicationCreateSerializer
            return ApplicationCreateSerializer
        return ApplicationListSerializer
    
    def perform_create(self, serializer):
        serializer.save(applicant=self.request.user)


class ApplicationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, and delete job applications
    """
    serializer_class = ApplicationDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        if getattr(self, 'swagger_fake_view', False):
            return Application.objects.none()
        user = self.request.user
        if user.is_admin:
            # Admins can access all applications
            return Application.objects.all()
        else:
            # Users can only access their own applications
            return Application.objects.filter(applicant=user)
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return ApplicationUpdateSerializer
        return ApplicationDetailSerializer


class ApplicationCreateView(generics.CreateAPIView):
    """
    Create new job application
    """
    serializer_class = ApplicationCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(applicant=self.request.user)


class AdminApplicationListView(generics.ListAPIView):
    """
    Admin view for all applications
    """
    queryset = Application.objects.all()
    serializer_class = ApplicationListSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'job', 'applicant']
    
    def get_queryset(self):
        # Only admins can access this view
        if getattr(self, 'swagger_fake_view', False):
            return Application.objects.none()
        if not self.request.user.is_admin:
            return Application.objects.none()
        return super().get_queryset()


class AdminApplicationDetailView(generics.RetrieveUpdateAPIView):
    """
    Admin application management
    """
    queryset = Application.objects.all()
    serializer_class = ApplicationDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        # Only admins can access this view
        if getattr(self, 'swagger_fake_view', False):
            return Application.objects.none()
        if not self.request.user.is_admin:
            return Application.objects.none()
        return super().get_queryset()


@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_application_status(request, pk):
    """
    Update application status (admin only)
    """
    try:
        application = Application.objects.get(pk=pk)
    except Application.DoesNotExist:
        return Response({'error': 'Application not found'}, status=status.HTTP_404_NOT_FOUND)
    
    # Only admins can update application status
    if not request.user.is_admin:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    serializer = ApplicationStatusUpdateSerializer(data=request.data)
    if serializer.is_valid():
        # Update application status
        application.status = serializer.validated_data['status']
        application.admin_notes = serializer.validated_data.get('admin_notes', application.admin_notes)
        application.interview_date = serializer.validated_data.get('interview_date', application.interview_date)
        application.interview_location = serializer.validated_data.get('interview_location', application.interview_location)
        application.reviewed_by = request.user
        application.save()
        
        return Response({
            'message': 'Application status updated successfully',
            'application': ApplicationDetailSerializer(application).data
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def application_stats_view(request):
    """
    Get application statistics
    """
    user = request.user
    
    if user.is_admin:
        # Admin can see all application stats
        total_applications = Application.objects.count()
        pending_applications = Application.objects.filter(status='pending').count()
        accepted_applications = Application.objects.filter(status='accepted').count()
        rejected_applications = Application.objects.filter(status='rejected').count()
        
        # Status breakdown
        status_breakdown = {}
        for status_choice in Application.STATUS_CHOICES:
            status_breakdown[status_choice[0]] = Application.objects.filter(status=status_choice[0]).count()
        
        return Response({
            'total_applications': total_applications,
            'pending_applications': pending_applications,
            'accepted_applications': accepted_applications,
            'rejected_applications': rejected_applications,
            'status_breakdown': status_breakdown
        })
    else:
        # Users can only see their own application stats
        user_applications = Application.objects.filter(applicant=user)
        total_applications = user_applications.count()
        pending_applications = user_applications.filter(status='pending').count()
        accepted_applications = user_applications.filter(status='accepted').count()
        rejected_applications = user_applications.filter(status='rejected').count()
        
        # Status breakdown for user
        status_breakdown = {}
        for status_choice in Application.STATUS_CHOICES:
            status_breakdown[status_choice[0]] = user_applications.filter(status=status_choice[0]).count()
        
        return Response({
            'total_applications': total_applications,
            'pending_applications': pending_applications,
            'accepted_applications': accepted_applications,
            'rejected_applications': rejected_applications,
            'status_breakdown': status_breakdown
        })


class UserApplicationListView(generics.ListAPIView):
    """
    User's own applications
    """
    serializer_class = ApplicationListSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'job']
    
    def get_queryset(self):
        return Application.objects.filter(applicant=self.request.user)
