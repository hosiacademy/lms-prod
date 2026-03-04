import os
import ast
import sys

def check_file_for_actions_method(filepath):
    """Check if a file has actions defined as a method"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        tree = ast.parse(content)
        
        for node in ast.walk(tree):
            # Check for class definitions
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    # Check for function definitions named 'actions'
                    if isinstance(item, ast.FunctionDef) and item.name == 'actions':
                        return True, f"Line {item.lineno}: def actions() in class {node.name}"
                    
                    # Check for property decorator on actions
                    if (isinstance(item, ast.FunctionDef) and item.name == 'actions' and
                        item.decorator_list):
                        for decorator in item.decorator_list:
                            if isinstance(decorator, ast.Name) and decorator.id == 'property':
                                return True, f"Line {item.lineno}: @property def actions() in class {node.name}"
        
        return False, None
        
    except Exception as e:
        return False, f"Parse error: {e}"

# Check all admin files
base_path = r'C:\Users\HosiTech\lms-monorepo\backend\apps'
print("Checking admin files for actions method issues...")
print("=" * 60)

for root, dirs, files in os.walk(base_path):
    if 'admin.py' in files:
        filepath = os.path.join(root, 'admin.py')
        has_problem, details = check_file_for_actions_method(filepath)
        
        if has_problem:
            print(f"❌ PROBLEM: {filepath}")
            print(f"   {details}")
            print()
        else:
            print(f"✓ OK: {filepath}")

print("=" * 60)
