# apps/payments/admin_views.py
import json
from decimal import Decimal
from datetime import timedelta
from django.http import JsonResponse
from django.db.models import Q, Sum, Count, Avg
from django.utils import timezone
from django.contrib.auth import get_user_model
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.payments.decorators import require_payment_admin, require_hr_admin, require_executive_admin
from apps.payments.models import (
    PaymentReference, PaymentTransaction, PaymentStatus,
    Enrollment, EnrollmentStatus, Order
)
from apps.enrollments.models import ProvisionalEnrollment
from apps.organizations.models import Company, CompanyLearner
from apps.learner_portal.models import Wishlist, CourseCart

User = get_user_model()


# ==================== PAYMENT ADMIN ENDPOINTS ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_payment_admin
def get_admin_payments(request):
    """Get payments for admin review"""
    status = request.GET.get('status')  # pending, verified, rejected
    filter_type = request.GET.get('filter')  # all, today, week, overdue
    search = request.GET.get('search', '')

    # Base query - get all payment references
    # Note: Using select_related/prefetch_related could optimize this
    queryset = PaymentReference.objects.all()

    # Apply status filter
    if status:
        queryset = queryset.filter(status=status)

    # Apply time filter
    now = timezone.now()
    if filter_type == 'today':
        queryset = queryset.filter(created_at__date=now.date())
    elif filter_type == 'week':
        week_ago = now - timedelta(days=7)
        queryset = queryset.filter(created_at__gte=week_ago)
    elif filter_type == 'overdue':
        queryset = queryset.filter(
            status='pending',
            payment_deadline__lt=now
        )

    # Apply search
    if search:
        queryset = queryset.filter(
            Q(reference__icontains=search) |
            Q(learner_name__icontains=search) |
            Q(learner_email__icontains=search) |
            Q(training_title__icontains=search)
        )

    # Group by status
    pending = []
    verified = []
    rejected = []

    for payment in queryset.order_by('-created_at'):
        payment_data = {
            'id': str(payment.id),
            'reference': payment.reference,
            'learner_name': payment.learner_name,
            'learner_email': payment.learner_email,
            'training_title': payment.training_title,
            'training_type': payment.training_type,
            'amount': float(payment.amount),
            'currency': payment.currency,
            'payment_deadline': payment.payment_deadline.isoformat() if payment.payment_deadline else None,
            'submitted_at': payment.generated_at.isoformat(),
            'days_remaining': payment.days_until_deadline,
            'company_name': payment.company_name or '',
        }

        if payment.status == 'pending':
            pending.append(payment_data)
        elif payment.status == 'verified':
            verified.append(payment_data)
        elif payment.status in ['cancelled', 'rejected']:
            rejected.append(payment_data)

    return JsonResponse({
        'pending': pending,
        'verified': verified,
        'rejected': rejected,
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_payment_admin
def verify_payment(request, payment_id):
    """Verify or reject a payment"""
    try:
        # Use DRF request.data which handles JSON parsing
        data = request.data
        status = data.get('status')  # 'verified' or 'rejected'
        notes = data.get('notes', '')

        # Get payment reference
        try:
            payment_ref = PaymentReference.objects.get(id=payment_id)
        except PaymentReference.DoesNotExist:
            return JsonResponse({'error': 'Payment not found'}, status=404)

        # Get associated provisional enrollment
        provisional = ProvisionalEnrollment.objects.filter(
            reference_code=payment_ref.reference,
            status='cash_pending'
        ).first()

        if status == 'verified':
            # Update payment reference
            payment_ref.status = 'verified'
            payment_ref.save()

            # Update provisional enrollment
            if provisional:
                provisional.status = 'confirmed'
                provisional.verified_by = request.user
                provisional.verified_at = timezone.now()
                provisional.verification_notes = notes
                provisional.save()

                # Activate the main enrollment if it exists
                enrollment = Enrollment.objects.filter(
                    learner_email=payment_ref.learner_email,
                    status=EnrollmentStatus.PENDING_PAYMENT
                ).first()

                if enrollment:
                    enrollment.status = EnrollmentStatus.ENROLLED
                    enrollment.enrolled_at = timezone.now()
                    enrollment.save()

            return JsonResponse({
                'success': True,
                'message': 'Payment verified successfully',
                'enrollment_status': 'active'
            })

        elif status == 'rejected':
            # Update payment reference
            payment_ref.status = 'cancelled'
            payment_ref.save()

            # Update provisional enrollment
            if provisional:
                provisional.status = 'rejected'
                provisional.verified_by = request.user
                provisional.verified_at = timezone.now()
                provisional.verification_notes = notes
                provisional.save()

                # Cancel the main enrollment
                enrollment = Enrollment.objects.filter(
                    learner_email=payment_ref.learner_email,
                    status=EnrollmentStatus.PENDING_PAYMENT
                ).first()

                if enrollment:
                    enrollment.status = EnrollmentStatus.CANCELLED
                    enrollment.save()

            return JsonResponse({
                'success': True,
                'message': 'Payment rejected',
                'enrollment_status': 'cancelled'
            })

        else:
            return JsonResponse({'error': 'Invalid status'}, status=400)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ==================== ENROLLMENT & OPERATIONS (PAYMENT ADMIN) ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_payment_admin
def get_operational_admin_data(request):
    """Get Operational data - enrollments, learners, certificates. Previously misattributed to HR."""
    search = request.GET.get('search', '')

    # Get enrollments
    enrollments_qs = Enrollment.objects.select_related('user').all()

    if search:
        enrollments_qs = enrollments_qs.filter(
            Q(learner_full_name__icontains=search) |
            Q(learner_email__icontains=search) |
            Q(learner_phone__icontains=search)
        )

    enrollments = []
    for e in enrollments_qs[:100]:
        try:
            enrolled_item = e.get_enrolled_item()
            training_title = getattr(enrolled_item, 'title', None) or getattr(enrolled_item, 'name', 'N/A')
        except:
            training_title = 'N/A'

        enrollments.append({
            'id': str(e.id),
            'learner_name': e.learner_full_name,
            'training_title': training_title,
            'status': e.status,
            'enrollment_date': e.created_at.isoformat(),
        })

    # Get learners (unique users with enrollments)
    learners_qs = User.objects.filter(enrollments__isnull=False).annotate(
        total_enrollments=Count('enrollments')
    ).distinct()

    if search:
        learners_qs = learners_qs.filter(
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )

    learners = []
    for u in learners_qs[:100]:
        learners.append({
            'id': str(u.id),
            'full_name': f"{u.first_name} {u.last_name}".strip() or u.username,
            'email': u.email,
            'phone': getattr(u, 'phone', 'N/A') or 'N/A',
            'total_enrollments': u.total_enrollments,
        })

    # Get certificates (placeholder - will be implemented when certificate model is ready)
    certificates = []

    # Try to get certificates if the model exists
    try:
        from apps.certificates.models import Certificate
        certs_qs = Certificate.objects.select_related('user').all()

        if search:
            certs_qs = certs_qs.filter(
                Q(user__first_name__icontains=search) |
                Q(user__last_name__icontains=search) |
                Q(user__email__icontains=search)
            )

        for cert in certs_qs[:100]:
            certificates.append({
                'id': str(cert.id),
                'learner_name': f"{cert.user.first_name} {cert.user.last_name}".strip() or cert.user.username,
                'training_title': getattr(cert, 'course_title', 'N/A'),
                'certificate_number': getattr(cert, 'certificate_number', 'N/A'),
                'issue_date': cert.created_at.date().isoformat() if hasattr(cert, 'created_at') else 'N/A',
            })
    except ImportError:
        # Certificate model doesn't exist yet
        pass

    return JsonResponse({
        'enrollments': enrollments,
        'learners': learners,
        'certificates': certificates,
        'companies': list(Company.objects.all().values('id', 'name', 'registration_number', 'is_verified', 'email', 'phone', 'city', 'country'))[:100],
        'provisional_enrollments': list(ProvisionalEnrollment.objects.filter(status='provisional').values(
            'id', 'user__email', 'enrollment_type', 'status', 'created_at', 'reference_code', 'programme__title'
        ))[:100]
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_payment_admin
def verify_provisional_enrollment(request, enrollment_id):
    """Verify or reject a provisional enrollment (e.g. for learnership prerequisites)"""
    try:
        data = request.data
        status = data.get('status')  # 'confirmed' or 'rejected'
        notes = data.get('notes', '')

        enrollment = ProvisionalEnrollment.objects.get(id=enrollment_id)
        
        if status == 'confirmed':
            enrollment.status = 'confirmed'
            enrollment.verified_by = request.user
            enrollment.verified_at = timezone.now()
            enrollment.verification_notes = notes
            enrollment.prerequisites_verified = True
            enrollment.confirm_enrollment() # This triggers AICERTS enrollment
            enrollment.save()
            
            return JsonResponse({'success': True, 'message': 'Enrollment confirmed and learner enrolled.'})
        
        elif status == 'rejected':
            enrollment.status = 'rejected'
            enrollment.verified_by = request.user
            enrollment.verified_at = timezone.now()
            enrollment.verification_notes = notes
            enrollment.save()
            
            return JsonResponse({'success': True, 'message': 'Enrollment rejected.'})
        
        return JsonResponse({'error': 'Invalid status'}, status=400)
        
    except ProvisionalEnrollment.DoesNotExist:
        return JsonResponse({'error': 'Enrollment not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ==================== EXECUTIVE ADMIN ENDPOINTS ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_executive_admin
def get_executive_analytics(request):
    """Get executive analytics and insights"""
    period = request.GET.get('period', 'month')  # day, week, month, quarter, year

    # Calculate date range
    now = timezone.now()
    if period == 'day':
        start_date = now - timedelta(days=1)
    elif period == 'week':
        start_date = now - timedelta(days=7)
    elif period == 'month':
        start_date = now - timedelta(days=30)
    elif period == 'quarter':
        start_date = now - timedelta(days=90)
    else:  # year
        start_date = now - timedelta(days=365)

    # Get payment transactions in period
    transactions = PaymentTransaction.objects.filter(
        status=PaymentStatus.SUCCESSFUL,
        created_at__gte=start_date
    )

    # Calculate KPIs
    total_revenue = transactions.aggregate(total=Sum('amount'))['total'] or Decimal('0')

    total_enrollments = Enrollment.objects.filter(
        created_at__gte=start_date
    ).count()

    active_learners = Enrollment.objects.filter(
        status=EnrollmentStatus.ENROLLED,
        created_at__gte=start_date
    ).values('user').distinct().count()

    completed = Enrollment.objects.filter(
        status=EnrollmentStatus.COMPLETED,
        created_at__gte=start_date
    ).count()

    completion_rate = (completed / total_enrollments * 100) if total_enrollments > 0 else 0

    pending_payments = PaymentReference.objects.filter(
        status='pending'
    ).count()

    # Revenue chart data (weekly breakdown)
    revenue_chart = []
    current_date = start_date
    while current_date <= now:
        week_end = current_date + timedelta(days=7)
        week_revenue = PaymentTransaction.objects.filter(
            status=PaymentStatus.SUCCESSFUL,
            created_at__gte=current_date,
            created_at__lt=week_end
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

        revenue_chart.append({
            'date': current_date.strftime('%Y-%m-%d'),
            'amount': float(week_revenue)
        })
        current_date = week_end

    # Enrollment stats
    enrollment_stats = {
        'active': Enrollment.objects.filter(status=EnrollmentStatus.ENROLLED).count(),
        'pending': Enrollment.objects.filter(status=EnrollmentStatus.PENDING_PAYMENT).count(),
        'completed': Enrollment.objects.filter(status=EnrollmentStatus.COMPLETED).count(),
        'cancelled': Enrollment.objects.filter(status=EnrollmentStatus.CANCELLED).count(),
    }

    # Top programs - group by enrollment type
    top_programs = []
    enrollment_by_type = Enrollment.objects.filter(
        created_at__gte=start_date,
        status=EnrollmentStatus.ENROLLED
    ).values('enrollment_type').annotate(
        enrollments=Count('id'),
        revenue=Sum('final_amount')
    ).order_by('-enrollments')[:5]

    for prog in enrollment_by_type:
        top_programs.append({
            'title': prog['enrollment_type'].replace('_', ' ').title(),
            'enrollments': prog['enrollments'],
            'revenue': float(prog['revenue'] or 0),
        })

    # Payment methods breakdown
    payment_methods = []
    methods_stats = PaymentTransaction.objects.filter(
        status=PaymentStatus.SUCCESSFUL,
        created_at__gte=start_date
    ).values('provider_method').annotate(
        count=Count('id')
    )

    total_transactions = sum(m['count'] for m in methods_stats)

    for method in methods_stats:
        percentage = (method['count'] / total_transactions * 100) if total_transactions > 0 else 0
        payment_methods.append({
            'name': method['provider_method'].replace('_', ' ').title() if method['provider_method'] else 'Unknown',
            'count': method['count'],
            'percentage': round(percentage, 1),
        })

    # Recent activity
    recent_activity = []

    # Recent enrollments
    recent_enrollments = Enrollment.objects.filter(
        status=EnrollmentStatus.ENROLLED
    ).order_by('-enrolled_at')[:5]

    for enrollment in recent_enrollments:
        recent_activity.append({
            'type': 'enrollment',
            'description': f'New enrollment: {enrollment.learner_full_name}',
            'timestamp': enrollment.enrolled_at.isoformat() if enrollment.enrolled_at else enrollment.created_at.isoformat(),
        })

    # Recent payments
    recent_payments = PaymentTransaction.objects.filter(
        status=PaymentStatus.SUCCESSFUL
    ).order_by('-completed_at')[:5]

    for payment in recent_payments:
        recent_activity.append({
            'type': 'payment',
            'description': f'Payment received: {payment.amount} {payment.currency}',
            'timestamp': payment.completed_at.isoformat() if payment.completed_at else payment.created_at.isoformat(),
        })

    # Sort recent activity by timestamp
    recent_activity.sort(key=lambda x: x['timestamp'], reverse=True)
    recent_activity = recent_activity[:10]

    return JsonResponse({
        'total_revenue': float(total_revenue),
        'total_enrollments': total_enrollments,
        'active_learners': active_learners,
        'completion_rate': round(completion_rate, 1),
        'pending_payments': pending_payments,
        'revenue_chart': revenue_chart,
        'enrollment_stats': enrollment_stats,
        'top_programs': top_programs,
        'payment_methods': payment_methods,
        'recent_activity': recent_activity,
        'enrollment_distribution': [
            {'name': 'Masterclass', 'value': Enrollment.objects.filter(enrollment_type='masterclass').count()},
            {'name': 'Learnership', 'value': Enrollment.objects.filter(enrollment_type='learnership').count()},
            {'name': 'Industry', 'value': Enrollment.objects.filter(enrollment_type='industry').count()},
            {'name': 'Custom', 'value': Enrollment.objects.filter(enrollment_type='custom_selection').count()},
        ]
    })


# ==================== SALES & MARKETING ENDPOINTS ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_payment_admin  # Sales & Marketing also needs high-level access
def get_sales_marketing_analytics(request):
    """Get sales and marketing specific analytics"""
    period = request.GET.get('period', 'month')
    
    # Calculate date range
    now = timezone.now()
    if period == 'day':
        start_date = now - timedelta(days=1)
    elif period == 'week':
        start_date = now - timedelta(days=7)
    elif period == 'month':
        start_date = now - timedelta(days=30)
    else:
        start_date = now - timedelta(days=365)

    # 1. Wishlist Stats
    total_wishlist_items = Wishlist.objects.count()
    new_wishlist_items = Wishlist.objects.filter(created_at__gte=start_date).count()
    converted_wishlist = Wishlist.objects.filter(converted_to_enrollment=True).count()
    conversion_rate = (converted_wishlist / total_wishlist_items * 100) if total_wishlist_items > 0 else 0

    wishlist_by_type = Wishlist.objects.values('training_type').annotate(count=Count('id')).order_by('-count')

    # 2. Cart Stats
    active_carts = CourseCart.objects.filter(status='active').count()
    abandoned_carts = CourseCart.objects.filter(status='abandoned').count()
    checkout_carts = CourseCart.objects.filter(status='checkout').count()
    completed_carts = CourseCart.objects.filter(status='completed').count()

    # 3. Sales Trends (Daily/Weekly based on period)
    sales_trend = []
    # Simplified trend for now
    for i in range(7):
        date = (now - timedelta(days=i)).date()
        daily_sales = PaymentTransaction.objects.filter(
            status=PaymentStatus.SUCCESSFUL,
            created_at__date=date
        ).aggregate(total=Sum('amount'))['total'] or 0
        sales_trend.append({
            'date': date.isoformat(),
            'amount': float(daily_sales)
        })

    # 4. Top Leads
    # We need to manually construct this list to avoid complex serializer logic for now
    # Or just use values()
    top_leads_qs = Wishlist.objects.filter(
        interest_level='high', 
        converted_to_enrollment=False
    ).select_related('user').order_by('-created_at')[:10]
    
    top_leads = []
    for lead in top_leads_qs:
        top_leads.append({
            'user__name': lead.user.get_full_name() or lead.user.username,
            'user__email': lead.user.email,
            'training_type': lead.training_type,
            'created_at': lead.created_at.isoformat(),
        })

    return JsonResponse({
        'wishlist': {
            'total': total_wishlist_items,
            'new': new_wishlist_items,
            'conversion_rate': round(conversion_rate, 1),
            'by_type': list(wishlist_by_type)
        },
        'cart': {
            'active': active_carts,
            'abandoned': abandoned_carts,
            'checkout': checkout_carts,
            'completed': completed_carts
        },
        'sales_trend': sales_trend,
        'top_leads': top_leads
    })


# ==================== HR ADMIN (PERSONNEL & INSTRUCTORS) ====================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_hr_admin
def get_hr_dashboard_data(request):
    """Get HR specific dashboard data - instructors, overtime, attendance stats"""
    from apps.facilitators.models import FacilitatorProfile

    # Try importing optional models, handle if they don't exist (deleted in migration 0008)
    OvertimeRequest = None
    FacilitatorAttendance = None
    EarningsAccrual = None
    
    try:
        from apps.facilitators.models import OvertimeRequest
    except ImportError:
        pass
        
    try:
        from apps.facilitators.models import FacilitatorAttendance
    except ImportError:
        pass

    try:
        from apps.facilitators.models import EarningsAccrual
    except ImportError:
        pass
    
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # 1. Instructor Stats
    total_instructors = User.objects.filter(role_id=2).count()
    # Check if is_suspended field exists on FacilitatorProfile (removed in migration 0008)
    # If removed, we can't filter by it.
    try:
        active_instructors = FacilitatorProfile.objects.filter(is_active=True).count()
        # Fallback logic if is_suspended was removed
        suspended_instructors = 0 
    except Exception:
         active_instructors = 0
         suspended_instructors = 0
    
    # 2. Recruitment/Applications
    pending_applications = FacilitatorProfile.objects.filter(is_active=False).count()

    # 3. Attendance Today
    today_clock_ins = 0
    active_sessions = 0
    if FacilitatorAttendance:
        today_clock_ins = FacilitatorAttendance.objects.filter(clock_in__gte=today_start).count()
        active_sessions = FacilitatorAttendance.objects.filter(status='active').count()

    # 4. Overtime Requests
    pending_overtime = 0
    if OvertimeRequest:
        pending_overtime = OvertimeRequest.objects.filter(status='pending').count()
    
    # 5. Monthly Payroll Summary
    monthly_accruals = 0
    if EarningsAccrual:
        monthly_accruals = EarningsAccrual.objects.filter(accrued_at__gte=month_start).aggregate(total=Sum('total_amount'))['total'] or 0

    return JsonResponse({
        'instructors': {
            'total': total_instructors,
            'active': active_instructors,
            'suspended': suspended_instructors,
            'pending_apps': pending_applications
        },
        'attendance': {
            'today_count': today_clock_ins,
            'active_now': active_sessions
        },
        'overtime': {
            'pending_count': pending_overtime
        },
        'payroll': {
            'monthly_total': float(monthly_accruals)
        }
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@require_hr_admin
def get_instructor_payroll_data(request):
    """Get all instructors and their current rates/hours"""
    from apps.facilitators.models import FacilitatorProfile
    instructors = User.objects.filter(role_id=2).select_related('facilitator_profile')  # Assuming related_name exists
    
    data = []
    for instructor in instructors:
        is_suspended = False
        try:
            # Check if has attribute first, as migration might have removed it
            if hasattr(instructor.facilitator_profile, 'is_suspended'):
                is_suspended = instructor.facilitator_profile.is_suspended
        except:
            # Fallback if profile doesn't exist
            pass
            
        data.append({
            'id': instructor.id,
            'name': instructor.get_full_name(),
            'email': instructor.email,
            'hourly_rate': float(instructor.hourly_rate),
            'balance': instructor.balance,
            'status': 'Suspended' if is_suspended else ('Active' if instructor.is_active else 'Inactive'),
            'is_suspended': is_suspended,
            'bank_name': instructor.bank_name or 'N/A',
            'account_number': instructor.bank_account_number or 'N/A',
        })
    
    return JsonResponse({'instructors': data})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@require_hr_admin
def update_instructor_rate(request, user_id):
    """Update an instructor's hourly rate"""
    try:
        data = request.data
        new_rate = data.get('hourly_rate')
        
        if new_rate is None:
            return JsonResponse({'error': 'hourly_rate is required'}, status=400)
            
        instructor = User.objects.get(id=user_id, role_id=2)
        instructor.hourly_rate = Decimal(str(new_rate))
        instructor.save()
        
        return JsonResponse({
            'success': True, 
            'message': 'Rate updated successfully',
            'new_rate': float(instructor.hourly_rate)
        })
    except User.DoesNotExist:
        return JsonResponse({'error': 'Instructor not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
