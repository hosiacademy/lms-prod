
import os

target_file = r'c:\Users\HosiTech\lms-monorepo\backend\apps\payments\models.py'
source_file = r'c:\Users\HosiTech\lms-monorepo\backend\tmp_models_append.py'

marker = 'return f"Deposit {self.id} - {self.amount} {self.currency}"'

try:
    # Read source content
    with open(source_file, 'r', encoding='utf-8') as f:
        append_content = f.read()

    # Read target content safely
    with open(target_file, 'rb') as f:
        content = f.read()
    
    # Try decode with replacement
    content_str = content.decode('utf-8', errors='replace')
    
    idx = content_str.find(marker)
    if idx == -1:
        print("Marker not found! Aborting.")
        # print(content_str[-500:]) 
        exit(1)
        
    end_idx = idx + len(marker)
    valid_content = content_str[:end_idx]
    
    # Write back clean file + append
    with open(target_file, 'w', encoding='utf-8') as f:
        f.write(valid_content)
        f.write("\n\n") # Ensure spacing
        f.write(append_content)
        
    print("SUCCESS: Repaired models.py")

except Exception as e:
    print(f"Error: {e}")
