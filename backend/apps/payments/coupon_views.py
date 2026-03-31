# apps/payments/coupon_views.py
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny


def _get_client_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


class ValidateCouponView(APIView):
    """
    POST /api/v1/payments/coupons/validate/
    Body: { code, amount, enrollment_type, country, email (optional) }
    Returns discount details without consuming the coupon.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        from .models import CouponCode, CouponRedemption

        code = (request.data.get('code') or '').strip().upper()
        if not code:
            return Response({'valid': False, 'message': 'No code provided.'}, status=400)

        try:
            coupon = CouponCode.objects.get(code=code)
        except CouponCode.DoesNotExist:
            return Response({'valid': False, 'message': 'Invalid coupon code.'}, status=200)

        now = timezone.now()

        if not coupon.is_active:
            return Response({'valid': False, 'message': 'This coupon is no longer active.'})
        if now < coupon.valid_from:
            return Response({'valid': False, 'message': 'This coupon is not yet valid.'})
        if now > coupon.valid_until:
            return Response({'valid': False, 'message': 'This coupon has expired.'})
        if coupon.usage_limit and coupon.times_used >= coupon.usage_limit:
            return Response({'valid': False, 'message': 'This coupon has reached its usage limit.'})

        # Product pathway check
        enrollment_type = request.data.get('enrollment_type', '')
        pathway_map = {
            'masterclass': 'masterclass',
            'industry_training': 'industry_training',
            'aicerts': 'aicerts',
            'custom_selection': 'custom',
            'learnership': 'learnership',
        }
        mapped = pathway_map.get(enrollment_type, enrollment_type)
        if coupon.product_pathway != 'all' and coupon.product_pathway != mapped:
            return Response({'valid': False, 'message': f'This coupon is not valid for {enrollment_type} enrollments.'})

        # Country check
        country = request.data.get('country', '').upper()
        if coupon.country_restriction and country and coupon.country_restriction.upper() != country:
            return Response({'valid': False, 'message': f'This coupon is only valid in {coupon.country_restriction}.'})

        # Minimum purchase
        try:
            amount = float(request.data.get('amount', 0))
        except (TypeError, ValueError):
            amount = 0.0
        if amount < float(coupon.min_purchase_amount):
            return Response({'valid': False, 'message': f'Minimum purchase of ${coupon.min_purchase_amount} required.'})

        # Per-user limit
        email = (request.data.get('email') or '').strip().lower()
        if email and coupon.per_user_limit:
            user_uses = CouponRedemption.objects.filter(coupon=coupon, email=email).count()
            if user_uses >= coupon.per_user_limit:
                return Response({'valid': False, 'message': 'You have already used this coupon.'})

        discount_amount = coupon.compute_discount(amount)
        final_amount = max(0.0, amount - discount_amount)

        days_left = (coupon.valid_until - now).days

        return Response({
            'valid': True,
            'coupon_id': coupon.id,
            'code': coupon.code,
            'name': coupon.name,
            'description': coupon.description,
            'discount_type': coupon.discount_type,
            'discount_value': float(coupon.discount_value),
            'max_discount_amount': float(coupon.max_discount_amount) if coupon.max_discount_amount else None,
            'discount_amount': discount_amount,
            'original_amount': amount,
            'final_amount': final_amount,
            'days_remaining': max(0, days_left),
            'message': 'Coupon applied successfully!',
        })


class RedeemCouponView(APIView):
    """
    POST /api/v1/payments/coupons/redeem/
    Called after successful payment to record redemption.
    Body: { code, amount, email, order_id (optional) }
    """
    permission_classes = [AllowAny]

    def post(self, request):
        from .models import CouponCode, CouponRedemption, Order

        code = (request.data.get('code') or '').strip().upper()
        email = (request.data.get('email') or '').strip().lower()
        try:
            amount = float(request.data.get('amount', 0))
        except (TypeError, ValueError):
            amount = 0.0

        if not code or not email:
            return Response({'success': False, 'message': 'Code and email required.'}, status=400)

        try:
            coupon = CouponCode.objects.get(code=code, is_active=True)
        except CouponCode.DoesNotExist:
            return Response({'success': False, 'message': 'Invalid coupon.'}, status=400)

        discount_amount = coupon.compute_discount(amount)
        final_amount = max(0.0, amount - discount_amount)

        order = None
        order_id = request.data.get('order_id')
        if order_id:
            try:
                order = Order.objects.get(id=order_id)
            except Order.DoesNotExist:
                pass

        user = request.user if request.user.is_authenticated else None

        CouponRedemption.objects.create(
            coupon=coupon,
            email=email,
            user=user,
            order=order,
            original_amount=amount,
            discount_amount=discount_amount,
            final_amount=final_amount,
            ip_address=_get_client_ip(request),
        )

        # Increment usage counter
        CouponCode.objects.filter(pk=coupon.pk).update(times_used=coupon.times_used + 1)

        return Response({'success': True, 'discount_amount': discount_amount, 'final_amount': final_amount})


class ListCouponsView(APIView):
    """
    GET /api/v1/payments/coupons/ — admin list (staff only)
    """
    def get(self, request):
        if not request.user.is_staff:
            return Response({'detail': 'Permission denied.'}, status=403)
        from .models import CouponCode
        now = timezone.now()
        qs = CouponCode.objects.all().order_by('-created_at')
        data = []
        for c in qs:
            data.append({
                'id': c.id,
                'code': c.code,
                'name': c.name,
                'discount_type': c.discount_type,
                'discount_value': float(c.discount_value),
                'product_pathway': c.product_pathway,
                'country_restriction': c.country_restriction,
                'times_used': c.times_used,
                'usage_limit': c.usage_limit,
                'valid_from': c.valid_from.isoformat(),
                'valid_until': c.valid_until.isoformat(),
                'is_active': c.is_active,
                'is_currently_valid': c.is_currently_valid,
            })
        return Response(data)
