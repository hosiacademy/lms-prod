# Hero Carousel Images Update

## Summary
Updated the hero section carousel to use images from the `assets/images/onboarding/` folder.

## Changes Made

### 1. **pubspec.yaml**
Added missing course images to the assets list:
- ✅ `assets/images/onboarding/course_3.png`
- ✅ `assets/images/onboarding/course_6.jpg`

### 2. **hero_carousel.dart**
Updated `_buildFallbackImage()` method to use all 8 course images:
```dart
final imageMap = {
  0: 'assets/images/onboarding/course_1.jpg',
  1: 'assets/images/onboarding/course_2.jpg',
  2: 'assets/images/onboarding/course_3.jpg',
  3: 'assets/images/onboarding/course_4.jpg',
  4: 'assets/images/onboarding/course_5.jpg',
  5: 'assets/images/onboarding/course_6.jpg',
  6: 'assets/images/onboarding/course_7.jpg',
  7: 'assets/images/onboarding/course_8.jpg',
};
```

### 3. **hero_carousel.remote.dart**
Updated `_heroImages` list to include all 8 images:
```dart
static const List<String> _heroImages = [
  'assets/images/onboarding/course_1.jpg',
  'assets/images/onboarding/course_2.jpg',
  'assets/images/onboarding/course_3.jpg',
  'assets/images/onboarding/course_4.jpg',
  'assets/images/onboarding/course_5.jpg',
  'assets/images/onboarding/course_6.jpg',
  'assets/images/onboarding/course_7.jpg',
  'assets/images/onboarding/course_8.jpg',
];
```

## Available Images
All images are located in `frontend/assets/images/onboarding/`:
- `course_1.jpg` - Masterclass featured image
- `course_2.jpg` - Course placeholder
- `course_3.jpg` / `course_3.png` - Course placeholder
- `course_4.jpg` - Masterclass 2
- `course_5.jpg` - Mobile learning
- `course_6.jpg` - Mobile learning 2
- `course_7.jpg` - Mobile learning 3
- `course_8.jpg` - Mobile learning 4

## Testing
To verify the changes:
1. Run `flutter clean` in the frontend directory
2. Run `flutter pub get`
3. Rebuild the Flutter app

## Files Modified
- `/home/tk/lms-prod/frontend/pubspec.yaml`
- `/home/tk/lms-prod/frontend/lib/src/presentation/pages/onboarding/widgets/sections/hero_carousel.dart`
- `/home/tk/lms-prod/frontend/lib/src/presentation/pages/onboarding/widgets/sections/hero_carousel.remote.dart`

---
**Date**: March 3, 2026
**Status**: ✅ Complete
