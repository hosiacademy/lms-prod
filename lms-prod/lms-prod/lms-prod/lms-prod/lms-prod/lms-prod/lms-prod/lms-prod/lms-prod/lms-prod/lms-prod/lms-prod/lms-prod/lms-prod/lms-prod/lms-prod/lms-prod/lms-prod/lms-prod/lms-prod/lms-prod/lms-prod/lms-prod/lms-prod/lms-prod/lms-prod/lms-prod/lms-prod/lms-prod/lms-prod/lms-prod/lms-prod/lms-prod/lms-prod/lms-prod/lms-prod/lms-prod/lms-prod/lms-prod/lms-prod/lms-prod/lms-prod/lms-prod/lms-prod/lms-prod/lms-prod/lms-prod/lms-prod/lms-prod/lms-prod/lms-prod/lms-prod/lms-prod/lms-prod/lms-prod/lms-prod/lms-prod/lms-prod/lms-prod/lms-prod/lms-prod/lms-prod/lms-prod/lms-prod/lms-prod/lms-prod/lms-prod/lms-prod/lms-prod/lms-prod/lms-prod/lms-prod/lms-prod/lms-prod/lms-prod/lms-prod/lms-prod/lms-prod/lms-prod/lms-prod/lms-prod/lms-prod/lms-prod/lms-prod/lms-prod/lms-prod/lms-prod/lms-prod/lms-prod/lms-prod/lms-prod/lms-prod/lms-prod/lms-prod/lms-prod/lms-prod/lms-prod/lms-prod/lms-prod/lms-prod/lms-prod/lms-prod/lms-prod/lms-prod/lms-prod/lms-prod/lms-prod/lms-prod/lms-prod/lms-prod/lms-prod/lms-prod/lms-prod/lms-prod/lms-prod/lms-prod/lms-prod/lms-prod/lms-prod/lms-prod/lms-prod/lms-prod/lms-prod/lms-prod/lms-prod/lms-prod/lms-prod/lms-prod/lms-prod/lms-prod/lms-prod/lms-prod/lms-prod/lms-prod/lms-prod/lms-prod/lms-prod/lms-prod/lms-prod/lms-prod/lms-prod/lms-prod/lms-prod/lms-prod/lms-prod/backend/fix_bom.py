import os
import codecs

def remove_bom(filepath):
    """Remove BOM character from a file"""
    try:
        # Read with BOM detection
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            content = f.read()
        
        # Write back without BOM
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return True, "Fixed"
    except Exception as e:
        return False, str(e)

# Fix all admin files
base_path = r'C:\Users\HosiTech\lms-monorepo\backend\apps'
print("Fixing BOM encoding in admin files...")
print("=" * 60)

for root, dirs, files in os.walk(base_path):
    if 'admin.py' in files:
        filepath = os.path.join(root, 'admin.py')
        success, message = remove_bom(filepath)
        
        if success:
            print(f"✓ Fixed: {filepath}")
        else:
            print(f"✗ Failed: {filepath} - {message}")

print("=" * 60)
print("Also fixing core/admin.py if it exists...")

core_admin = r'C:\Users\HosiTech\lms-monorepo\backend\core\admin.py'
if os.path.exists(core_admin):
    success, message = remove_bom(core_admin)
    if success:
        print(f"✓ Fixed: {core_admin}")
    else:
        print(f"✗ Failed: {core_admin} - {message}")

print("=" * 60)
