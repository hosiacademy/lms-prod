import os
import ast

def check_admin_file(filepath):
    """Properly check admin file for actions issues"""
    print(f"\nChecking: {filepath}")
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.splitlines()
        
        tree = ast.parse(content)
        
        issues = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_name = node.name
                
                # Check if this looks like an admin class
                is_admin_class = False
                for base in node.bases:
                    if isinstance(base, ast.Name):
                        if 'Admin' in base.id or 'ModelAdmin' in base.id:
                            is_admin_class = True
                            break
                
                if is_admin_class or 'Admin' in class_name:
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef) and item.name == 'actions':
                            # Get the line
                            line = lines[item.lineno - 1].strip()
                            issues.append(f"  Line {item.lineno}: {class_name}.{item.name}() - '{line}'")
                            
                            # Check decorators
                            if item.decorator_list:
                                for decorator in item.decorator_list:
                                    if isinstance(decorator, ast.Name):
                                        issues.append(f"    Decorator: @{decorator.id}")
        
        if issues:
            for issue in issues:
                print(issue)
        else:
            print("  ✓ No actions methods found")
            
    except UnicodeDecodeError:
        # Try with utf-8-sig (with BOM)
        with open(filepath, 'r', encoding='utf-8-sig') as f:
            content = f.read()
        print("  ⚠️  File has BOM, but we read it anyway")
        
        # Re-parse
        tree = ast.parse(content)
        lines = content.splitlines()
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, ast.FunctionDef) and item.name == 'actions':
                        line = lines[item.lineno - 1].strip()
                        print(f"  ⚠️  Line {item.lineno}: {node.name}.actions() - '{line}'")
    
    except Exception as e:
        print(f"  Error: {e}")

# Check all admin files
base_path = r'C:\Users\HosiTech\lms-monorepo\backend\apps'
print("Checking admin files for actions methods...")
print("=" * 60)

admin_files = []
for root, dirs, files in os.walk(base_path):
    if 'admin.py' in files:
        admin_files.append(os.path.join(root, 'admin.py'))

# Also check core
core_admin = r'C:\Users\HosiTech\lms-monorepo\backend\core\admin.py'
if os.path.exists(core_admin):
    admin_files.append(core_admin)

for admin_file in admin_files:
    check_admin_file(admin_file)

print("=" * 60)
