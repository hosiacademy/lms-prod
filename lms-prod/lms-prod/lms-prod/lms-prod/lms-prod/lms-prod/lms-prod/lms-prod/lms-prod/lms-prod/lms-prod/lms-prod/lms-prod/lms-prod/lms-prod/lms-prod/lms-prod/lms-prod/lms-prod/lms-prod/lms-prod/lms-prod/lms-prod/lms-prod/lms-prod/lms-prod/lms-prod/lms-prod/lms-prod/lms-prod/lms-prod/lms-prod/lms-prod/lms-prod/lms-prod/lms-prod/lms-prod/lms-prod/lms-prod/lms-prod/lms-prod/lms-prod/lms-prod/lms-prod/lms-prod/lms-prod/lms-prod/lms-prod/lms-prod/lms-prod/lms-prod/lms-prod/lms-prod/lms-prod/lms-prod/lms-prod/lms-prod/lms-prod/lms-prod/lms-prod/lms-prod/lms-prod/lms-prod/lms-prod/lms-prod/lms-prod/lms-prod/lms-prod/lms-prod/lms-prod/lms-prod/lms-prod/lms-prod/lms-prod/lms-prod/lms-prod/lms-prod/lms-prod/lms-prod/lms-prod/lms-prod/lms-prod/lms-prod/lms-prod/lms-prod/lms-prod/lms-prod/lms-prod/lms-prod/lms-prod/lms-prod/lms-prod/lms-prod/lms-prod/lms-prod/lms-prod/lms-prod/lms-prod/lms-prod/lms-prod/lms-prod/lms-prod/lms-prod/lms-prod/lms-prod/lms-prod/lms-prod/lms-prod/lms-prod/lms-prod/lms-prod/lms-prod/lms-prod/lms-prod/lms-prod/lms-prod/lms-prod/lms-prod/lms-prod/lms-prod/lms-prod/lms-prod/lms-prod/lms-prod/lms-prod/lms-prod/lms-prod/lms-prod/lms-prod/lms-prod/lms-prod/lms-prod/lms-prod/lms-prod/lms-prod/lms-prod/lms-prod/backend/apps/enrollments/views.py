# apps/enrollments/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from .models import ProvisionalEnrollment
from .serializers import ProvisionalEnrollmentSerializer, ProvisionalEnrollmentCreateSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_provisional_enrollment(request):
    """
    Create provisional enrollment for cash payments or learnership verification.

    Cash payments: status=cash_pending, expires in 14 days
    Learnership online: status=provisional, expires in 7 days (prerequisite verification)
    """

    serializer = ProvisionalEnrollmentCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    programme_id = serializer.validated_data.get('programme_id')
    enrollment_type = serializer.validated_data['enrollment_type']
    payment_method = serializer.validated_data.get('payment_method', 'cash')

    # Determine status based on payment method and enrollment type
    if payment_method == 'cash':
        initial_status = 'cash_pending'
    elif enrollment_type == 'learnership':
        initial_status = 'provisional'
    else:
        return Response({
            'error': 'Provisional enrollment not needed for this type'
        }, status=status.HTTP_400_BAD_REQUEST)

    # Create provisional enrollment
    provisional = ProvisionalEnrollment.objects.create(
        user=request.user,
        programme_id=programme_id,
        enrollment_type=enrollment_type,
        status=initial_status,
        metadata={
            'corporate_details': serializer.validated_data.get('corporate_details'),
            'individual_details': serializer.validated_data.get('individual_details'),
            'payment_method': payment_method,
        }
    )

    # Send notification email (async task)
    try:
        from .tasks import send_provisional_enrollment_email
        send_provisional_enrollment_email.delay(provisional.id)
    except ImportError:
        # Tasks not yet implemented
        pass

    # Get office details for cash payments
    office_details = None
    if initial_status == 'cash_pending':
        office_details = get_office_details(request.user.country if hasattr(request.user, 'country') else 'ZW')

    return Response({
        'reference_code': provisional.reference_code,
        'status': provisional.status,
        'expires_at': provisional.expires_at,
        'office_details': office_details,
        'enrollment': ProvisionalEnrollmentSerializer(provisional).data
    }, status=status.HTTP_201_CREATED)


def get_office_details(country_code):
    """
    Get office payment details for a country.

    TODO: Store in database or configuration
    """
    office_map = {
        'ZW': {
            'name': 'Hosi Academy Zimbabwe Office',
            'address': '123 Main Street, Harare',
            'phone': '+263 123 456 789',
            'email': 'payments.zw@hosiacademy.com',
            'hours': 'Mon-Fri: 8:00 AM - 5:00 PM',
        },
        'ZA': {
            'name': 'Hosi Academy South Africa Office',
            'address': '456 Market Street, Johannesburg',
            'phone': '+27 123 456 789',
            'email': 'payments.za@hosiacademy.com',
            'hours': 'Mon-Fri: 8:00 AM - 5:00 PM',
        },
        'NG': {
            'name': 'Hosi Academy Nigeria Office',
            'address': '789 Victoria Island, Lagos',
            'phone': '+234 123 456 789',
            'email': 'payments.ng@hosiacademy.com',
            'hours': 'Mon-Fri: 9:00 AM - 5:00 PM',
        },
        'KE': {
            'name': 'Hosi Academy Kenya Office',
            'address': 'Westlands, Nairobi',
            'phone': '+254 123 456 789',
            'email': 'payments.ke@hosiacademy.com',
            'hours': 'Mon-Fri: 8:30 AM - 5:30 PM',
        },
        # Add more countries as needed
    }

    return office_map.get(country_code, {
        'name': 'Hosi Academy',
        'email': 'payments@hosiacademy.com',
        'note': 'Please contact us for office details in your country'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_provisional_enrollments(request):
    """Get user's provisional enrollments"""
    enrollments = ProvisionalEnrollment.objects.filter(user=request.user)
    serializer = ProvisionalEnrollmentSerializer(enrollments, many=True)
    return Response(serializer.data)
