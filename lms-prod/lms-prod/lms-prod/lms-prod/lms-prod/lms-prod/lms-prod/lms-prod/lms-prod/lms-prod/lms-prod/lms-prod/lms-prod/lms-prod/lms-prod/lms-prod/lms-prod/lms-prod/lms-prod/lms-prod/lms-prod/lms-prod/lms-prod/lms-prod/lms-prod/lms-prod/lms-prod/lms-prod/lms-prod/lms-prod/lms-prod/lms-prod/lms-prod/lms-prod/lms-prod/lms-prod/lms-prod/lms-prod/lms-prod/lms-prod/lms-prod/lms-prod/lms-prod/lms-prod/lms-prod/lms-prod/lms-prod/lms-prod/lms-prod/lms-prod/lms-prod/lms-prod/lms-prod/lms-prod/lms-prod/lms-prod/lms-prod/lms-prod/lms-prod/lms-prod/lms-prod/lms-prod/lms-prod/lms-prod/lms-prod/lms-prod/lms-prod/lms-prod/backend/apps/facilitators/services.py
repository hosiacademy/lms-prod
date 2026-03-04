# apps/facilitators/services.py
# Updated with full sync_courses_for_facilitators() implementation
# This function now properly fetches courses from the AICERTs API,
# syncs them into AiCertsCourse model, and prepares for facilitator assignments

from django.db.models import Q, F, Count, Avg
from django.utils import timezone
from datetime import timedelta
import logging
import requests

from apps.aicerts_courses.models import AiCertsCourse  # Raw courses model
from .models import FacilitatorProfile, CourseAssignment, FacilitatorRating

logger = logging.getLogger(__name__)


def sync_courses_for_facilitators(force: bool = False) -> dict:
    """
    Full sync: Fetch all courses from AICERTs public API, sync them to AiCertsCourse model,
    skip self-paced if needed, and return stats for facilitator assignment preparation.
    
    This mirrors the behavior of sync_courses.py but adds facilitator-ready stats.
    
    Args:
        force (bool): If True, force sync even if recent sync exists
    
    Returns:
        dict: {'synced': int, 'skipped': int, 'total': int}
    """
    base_url = 'https://www.aicerts.ai/wp-json/aicerts-api/v1/courses'
    per_page = 100
    page = 1
    params = {'page': page, 'per_page': per_page}
    
    # Optional: Skip if last sync was recent (unless force=True)
    if not force:
        last_sync = AiCertsCourse.objects.aggregate(last=timezone.now().max('synced_at'))['last']
        if last_sync and timezone.now() - last_sync < timedelta(hours=24):
            logger.info("Recent sync detected - skipping unless --force used")
            return {'synced': 0, 'skipped': 0, 'total': 0}

    logger.info("Starting full AICERTs course sync for facilitators...")

    try:
        # Fetch first page
        response = requests.get(base_url, params=params, timeout=30)
        response.raise_for_status()
        api_data = response.json()
        all_courses = api_data.get('data', [])
        
        # Fetch remaining pages
        total_pages = api_data.get('total_pages', 1)
        for p in range(2, total_pages + 1):
            params['page'] = p
            response = requests.get(base_url, params=params, timeout=30)
            response.raise_for_status()
            all_courses += response.json().get('data', [])

        synced = 0
        skipped = 0

        for item in all_courses:
            # Skip self-paced courses (example logic - adjust as needed)
            if 'self-paced' in item.get('title', '').lower() or item.get('type') == 'self-paced':
                skipped += 1
                continue

            # Sync to AiCertsCourse model (same as sync_courses.py)
            course, created = AiCertsCourse.objects.update_or_create(
                external_id=str(item['id']),
                defaults={
                    'fullname': item['title'],
                    'shortname': item['title'][:100],
                    'summary': item.get('description', ''),
                    'category_name': ','.join(item.get('categories', [])),
                    'raw_data': {
                        'api_data': item,
                        'certificate_badge_url': item.get('certificate_badge_url', ''),
                        'feature_image_url': item.get('feature_image_url', ''),
                        'lms_course_id': item.get('lms_course_id', ''),
                    },
                    'synced_at': timezone.now(),
                }
            )

            if created:
                synced += 1
                logger.info(f"Created new course: {item['title'][:60]}...")
            else:
                synced += 1  # Count as updated too for stats
                logger.debug(f"Updated existing course: {item['title'][:60]}...")

        total = len(all_courses)
        logger.info(f"Sync complete: {synced} courses processed, {skipped} skipped (self-paced), total fetched: {total}")

        return {'synced': synced, 'skipped': skipped, 'total': total}

    except requests.RequestException as e:
        logger.error(f"AICERTs API fetch failed: {e}")
        raise ValueError(f"AICERTs API fetch failed: {e}")
    except Exception as e:
        logger.error(f"Unexpected error during sync: {e}")
        raise


def suggest_facilitator_for_course(course, limit=5):
    """
    Suggest facilitators for a course based on specialization, performance, and availability.
    """
    try:
        facilitators = FacilitatorProfile.objects.filter(
            is_active=True,
            is_available=True
        ).annotate(
            current_count=Count('course_assignments', filter=Q(course_assignments__status__in=['assigned', 'ongoing']))
        ).filter(
            current_count__lt=F('max_courses')
        )
        
        suggestions = []
        for facilitator in facilitators:
            score = calculate_facilitator_suitability(facilitator, course)
            suggestions.append({
                'facilitator': facilitator,
                'score': score
            })
        
        suggestions.sort(key=lambda x: x['score'], reverse=True)
        return [s['facilitator'] for s in suggestions[:limit]]
        
    except Exception as e:
        logger.error(f"Error suggesting facilitators for course {course}: {e}")
        return FacilitatorProfile.objects.none()


def calculate_facilitator_suitability(facilitator, course):
    """
    Calculate a suitability score for a facilitator for a specific course (0-100).
    """
    score = 0.0
    
    # 1. Performance score (40% weight)
    performance_score = facilitator.overall_rating * 0.4
    
    # 2. Availability score (30% weight)
    utilization = facilitator.utilization_rate
    availability_score = max(0, 100 - utilization) * 0.3
    
    # 3. Experience score (20% weight)
    experience_score = min(facilitator.years_experience * 2, 100) * 0.2
    
    # 4. Specialization match score (10% weight)
    specialization_score = 0.0
    if facilitator.specialization and course.fullname:
        specialization_keywords = [kw.lower() for kw in facilitator.specialization.split(',')]
        course_keywords = course.fullname.lower().split()
        matches = sum(1 for kw in specialization_keywords if any(kw in word for word in course_keywords))
        specialization_score = min(matches * 20, 100) * 0.1
    
    score = performance_score + availability_score + experience_score + specialization_score
    return min(score, 100)


def update_facilitator_performance(facilitator_id):
    """
    Update performance metrics for a specific facilitator.
    """
    try:
        facilitator = FacilitatorProfile.objects.get(id=facilitator_id)
        
        ratings = FacilitatorRating.objects.filter(facilitator=facilitator)
        avg_rating = ratings.aggregate(avg=Avg('rating'))['avg'] if ratings.exists() else 0.0
        
        total_assignments = facilitator.course_assignments.count()
        completed_assignments = facilitator.course_assignments.filter(status='completed').count()
        
        completion_rate = (completed_assignments / total_assignments * 100) if total_assignments > 0 else 0.0
        
        overall_rating = (avg_rating * 20 * 0.6) + (completion_rate * 0.4)
        facilitator.overall_rating = min(overall_rating, 100)
        
        # Set performance band
        if facilitator.overall_rating >= 90:
            facilitator.performance_band = 'excellent'
        elif facilitator.overall_rating >= 75:
            facilitator.performance_band = 'good'
        elif facilitator.overall_rating >= 60:
            facilitator.performance_band = 'satisfactory'
        elif facilitator.overall_rating >= 40:
            facilitator.performance_band = 'needs_improvement'
        else:
            facilitator.performance_band = 'poor'
        
        facilitator.save()
        logger.info(f"Updated performance for {facilitator.facilitator_id}: rating={facilitator.overall_rating:.1f}")
        return True
        
    except FacilitatorProfile.DoesNotExist:
        logger.error(f"Facilitator {facilitator_id} not found")
        return False
    except Exception as e:
        logger.error(f"Error updating performance: {e}")
        return False


def auto_assign_facilitators():
    """
    Automatically assign unassigned courses to suitable facilitators (scheduled task).
    """
    try:
        # Use AiCertsCourse since that's what sync uses
        from apps.aicerts_courses.models import AiCertsCourse
        
        unassigned_courses = AiCertsCourse.objects.filter(
            is_active=True
        ).exclude(
            facilitator_assignments__status__in=['assigned', 'ongoing']
        )[:10]  # Limit per run
        
        assignments_made = 0
        
        for course in unassigned_courses:
            suggestions = suggest_facilitator_for_course(course, limit=3)
            if suggestions:
                facilitator = suggestions[0]
                CourseAssignment.objects.create(
                    facilitator=facilitator,
                    course=course,
                    status='assigned',
                    start_date=timezone.now().date(),
                    expected_end_date=timezone.now().date() + timedelta(days=30)
                )
                assignments_made += 1
                logger.info(f"Auto-assigned {facilitator} to {course.fullname}")
        
        logger.info(f"Auto-assignment complete: {assignments_made} new assignments")
        return assignments_made
        
    except Exception as e:
        logger.error(f"Auto-assign error: {e}")
        return 0