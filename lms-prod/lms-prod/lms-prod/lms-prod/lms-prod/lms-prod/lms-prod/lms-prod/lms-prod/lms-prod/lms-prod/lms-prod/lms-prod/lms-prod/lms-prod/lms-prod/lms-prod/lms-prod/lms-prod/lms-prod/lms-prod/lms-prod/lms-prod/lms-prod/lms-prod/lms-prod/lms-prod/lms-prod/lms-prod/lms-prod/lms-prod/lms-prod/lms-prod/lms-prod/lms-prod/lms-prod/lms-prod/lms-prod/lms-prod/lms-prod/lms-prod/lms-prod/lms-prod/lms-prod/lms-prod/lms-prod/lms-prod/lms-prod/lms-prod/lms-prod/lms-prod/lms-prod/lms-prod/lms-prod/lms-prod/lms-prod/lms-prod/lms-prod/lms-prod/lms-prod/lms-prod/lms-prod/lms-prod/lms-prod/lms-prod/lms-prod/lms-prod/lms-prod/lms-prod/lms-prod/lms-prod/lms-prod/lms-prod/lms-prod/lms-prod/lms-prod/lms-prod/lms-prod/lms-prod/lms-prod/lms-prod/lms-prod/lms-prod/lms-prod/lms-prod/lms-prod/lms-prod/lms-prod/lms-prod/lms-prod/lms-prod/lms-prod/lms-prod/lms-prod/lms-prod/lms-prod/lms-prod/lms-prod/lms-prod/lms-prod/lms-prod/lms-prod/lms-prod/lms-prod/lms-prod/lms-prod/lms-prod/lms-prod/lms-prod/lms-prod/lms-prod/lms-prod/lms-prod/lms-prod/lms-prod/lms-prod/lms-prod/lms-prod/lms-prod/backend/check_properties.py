import os
import ast

def find_actions_properties(filepath):
    """Find any property or dynamic actions definitions"""
    issues = []
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tree = ast.parse(content)
        
        for node in ast.walk(tree):
            # Check for property decorators
            if isinstance(node, ast.FunctionDef) and node.name == 'actions':
                # Check decorators
                for decorator in node.decorator_list:
                    if isinstance(decorator, ast.Name):
                        if decorator.id == 'property':
                            issues.append(f"Line {node.lineno}: @property def actions()")
                        elif decorator.id in ['cached_property', 'staticmethod', 'classmethod']:
                            issues.append(f"Line {node.lineno}: @{decorator.id} def actions()")
                    
                    # Check for @property() with call
                    if isinstance(decorator, ast.Call):
                        if isinstance(decorator.func, ast.Name) and decorator.func.id == 'property':
                            issues.append(f"Line {node.lineno}: @property() def actions()")
                
                # Also check if it returns something that's not iterable
                issues.append(f"Line {node.lineno}: def actions(): function definition")
    
    except Exception as e:
        issues.append(f"Parse error: {e}")
    
    return issues

# Check all admin files
base_path = r'C:\Users\HosiTech\lms-monorepo\backend\apps'
print("Checking for actions properties and methods...")
print("=" * 60)

for root, dirs, files in os.walk(base_path):
    if 'admin.py' in files:
        filepath = os.path.join(root, 'admin.py')
        issues = find_actions_properties(filepath)
        
        if issues:
            print(f"\n❌ {filepath}")
            for issue in issues:
                print(f"   {issue}")
        else:
            print(f"✓ {filepath}")

print("=" * 60)
