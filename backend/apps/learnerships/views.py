from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import LearnershipProgramme, LearnershipEnrollment
from .serializers import LearnershipProgrammeSerializer, LearnershipEnrollmentSerializer


# -----------------------------
# Learnership Programme API
# -----------------------------
class LearnershipProgrammeViewSet(viewsets.ModelViewSet):
    queryset = LearnershipProgramme.objects.all()
    serializer_class = LearnershipProgrammeSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        # Allow viewing active programmes publicly
        queryset = LearnershipProgramme.objects.filter(active=True)

        # Filtering
        specialization = self.request.query_params.get('specialization')
        country = self.request.query_params.get('country')
        status = self.request.query_params.get('status')
        nqf_level = self.request.query_params.get('nqf_level')
        delivery_mode = self.request.query_params.get('delivery_mode')
        
        # Instructor filter - instructors see only their assigned programmes
        if self.request.user.is_authenticated and self.request.user.role_id == 2:  # Instructor
            instructor_param = self.request.query_params.get('instructor', None)
            if instructor_param == 'me':
                queryset = queryset.filter(instructor=self.request.user)

        if specialization:
            queryset = queryset.filter(specialization=specialization)
        if country:
            queryset = queryset.filter(country=country)
        if status:
            queryset = queryset.filter(status=status)
        if nqf_level:
            queryset = queryset.filter(nqf_level=nqf_level)
        if delivery_mode:
            queryset = queryset.filter(delivery_mode=delivery_mode)

        return queryset
    
    @action(detail=False, methods=['get'])
    def my_learnerships(self, request):
        """Get learnerships assigned to the current instructor"""
        if not request.user.is_authenticated or request.user.role_id != 2:
            return Response(
                {'error': 'Only instructors can access this endpoint'},
                status=403
            )
        
        learnerships = LearnershipProgramme.objects.filter(
            instructor=request.user,
            active=True
        )
        serializer = self.get_serializer(learnerships, many=True)
        return Response(serializer.data)


# -----------------------------
# Learnership Enrollment API
# -----------------------------
class LearnershipEnrollmentViewSet(viewsets.ModelViewSet):
    queryset = LearnershipEnrollment.objects.all()
    serializer_class = LearnershipEnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Students see only their own enrollments
        if user.role_id == 3:  # Student/Learner
            return self.queryset.filter(user=user)
        # Instructors can see enrollments for their assigned programmes
        if user.role_id == 2:  # Instructor
            programme_ids = LearnershipProgramme.objects.filter(
                instructor=user
            ).values_list('id', flat=True)
            return self.queryset.filter(programme_id__in=programme_ids)
        return self.queryset
