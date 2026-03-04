import os

base_path = r'C:\Users\HosiTech\lms-monorepo\backend\apps'
print("Checking __init__.py files for monkey patches...")
print("=" * 60)

for root, dirs, files in os.walk(base_path):
    if '__init__.py' in files:
        filepath = os.path.join(root, '__init__.py')
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Check for problematic patterns
            patterns = [
                'monkey',
                'patch',
                '_check_action_permission_methods',
                'django.contrib.admin',
                'checks.',
                'ModelAdmin',
                'actions'
            ]
            
            issues = []
            for pattern in patterns:
                if pattern in content:
                    # Get context
                    lines = content.splitlines()
                    for i, line in enumerate(lines):
                        if pattern in line:
                            issues.append(f"Line {i+1}: {line.strip()}")
            
            if issues:
                print(f"\n⚠️  {filepath}")
                for issue in issues[:3]:  # Show first 3 issues
                    print(f"   {issue}")
                if len(issues) > 3:
                    print(f"   ... and {len(issues)-3} more")
        except Exception as e:
            print(f"\nError reading {filepath}: {e}")

print("=" * 60)
