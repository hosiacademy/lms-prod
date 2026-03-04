from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
import requests
from django.db.models import Q
from .models import Masterclass

def masterclass_list(request):
    """List all masterclasses with filtering - return JSON for API"""
    # Get query parameters
    stream_type = request.GET.get('stream_type')
    tier = request.GET.get('tier')
    focus_area = request.GET.get('focus_area')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    page = int(request.GET.get('page', 1))
    
    # Start with all masterclasses
    masterclasses = Masterclass.objects.all().order_by('start_date')
    
    # Apply filters if provided
    if stream_type:
        masterclasses = masterclasses.filter(stream_type=stream_type)
    
    if tier:
        masterclasses = masterclasses.filter(tier=tier)
    
    if focus_area:
        masterclasses = masterclasses.filter(focus_area__icontains=focus_area)
    
    if min_price:
        try:
            masterclasses = masterclasses.filter(price__gte=float(min_price))
        except ValueError:
            pass
    
    if max_price:
        try:
            masterclasses = masterclasses.filter(price__lte=float(max_price))
        except ValueError:
            pass
    
    # Simple pagination
    per_page = 20
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    paginated_masterclasses = masterclasses[start_idx:end_idx]
    
    # Return JSON response for API
    results = []
    for mc in paginated_masterclasses:
        # Get feature image from linked AICERTS courses
        feature_image_url = None
        first_course = mc.provider_courses.first()
        if first_course:
            feature_image_url = first_course.feature_image_url

        results.append({
            'id': mc.id,
            'title': mc.title,
            'slug': mc.slug,
            'description': mc.description,
            'status': mc.status,
            'stream_type': mc.stream_type,
            'tier': mc.tier,
            'focus_area': mc.focus_area,
            'start_date': mc.start_date.isoformat() if mc.start_date else None,
            'end_date': mc.end_date.isoformat() if mc.end_date else None,
            'city': mc.city,
            'country': mc.country_name,
            'country_name': mc.country_name,
            'venue': mc.venue,
            'price': float(mc.price) if mc.price else None,
            'price_usd': float(mc.price) if mc.price else None,
            'currency': mc.currency,
            'is_featured': mc.is_featured,
            'seats_remaining': mc.seats_remaining,
            'is_full': mc.is_full,
            'feature_image_url': feature_image_url,  # Added: Image from linked AICERTS course
        })

    data = {
        'count': masterclasses.count(),
        'page': page,
        'per_page': per_page,
        'results': results
    }
    return JsonResponse(data)

def masterclass_detail(request, slug):
    """Masterclass detail view"""
    masterclass = get_object_or_404(Masterclass, slug=slug)
    
    data = {
        'id': masterclass.id,
        'title': masterclass.title,
        'slug': masterclass.slug,
        'description': masterclass.description,
        'status': masterclass.status,
        'stream_type': masterclass.stream_type,  # Added this field
        'tier': masterclass.tier,  # Added this field
        'focus_area': masterclass.focus_area,  # Added this field
        'start_date': masterclass.start_date.isoformat() if masterclass.start_date else None,
        'end_date': masterclass.end_date.isoformat() if masterclass.end_date else None,
        'city': masterclass.city,
        'country': masterclass.country_name,  # Added 'country' alias
        'country_name': masterclass.country_name,
        'country_code': masterclass.country_code,
        'venue': masterclass.venue,
        'price': float(masterclass.price) if masterclass.price else None,  # Convert to float
        'price_usd': float(masterclass.price) if masterclass.price else None,  # Added price_usd alias
        'currency': masterclass.currency,
        'is_featured': masterclass.is_featured,
        'max_participants': masterclass.max_participants,
        'current_participants': masterclass.current_participants,
        'seats_remaining': masterclass.seats_remaining,
        'is_full': masterclass.is_full,
        'duration_days': masterclass.duration_days,
        'location_display': masterclass.location_display,
        'formatted_price': masterclass.formatted_price,
        'notes': masterclass.notes,
        'created_at': masterclass.created_at.isoformat() if masterclass.created_at else None,
        'updated_at': masterclass.updated_at.isoformat() if masterclass.updated_at else None,
    }
    return JsonResponse(data)

def proxy_aicerts_image(request):
    """
    Proxy image requests to bypass CORS for aicerts.ai.
    Adds necessary CORS headers for Flutter Web.
    """
    url = request.GET.get('url')
    if not url:
        return HttpResponse("Missing URL", status=400)
    
    # Security check: only allow aicerts.ai
    if not url.startswith("https://www.aicerts.ai/") and not url.startswith("http://www.aicerts.ai/"):
        return HttpResponse("Invalid domain", status=403)
        
    try:
        fetch_headers = {'User-Agent': 'Mozilla/5.0'}
        resp = requests.get(url, stream=True, headers=fetch_headers, timeout=10)
        resp.raise_for_status()
        
        # Determine content type: prefer SVG for .svg URLs or explicit format=svg
        content_type = resp.headers.get('Content-Type', 'application/octet-stream')
        if url.lower().endswith('.svg') or request.GET.get('format') == 'svg':
            content_type = 'image/svg+xml'
            
        response = HttpResponse(resp.content, content_type=content_type)
        
        # Essential for Flutter Web
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        
        # Cache for performance
        response['Cache-Control'] = 'public, max-age=86400'
        
        return response
    except Exception as e:
        return HttpResponse(f"Error fetching image: {str(e)}", status=500)