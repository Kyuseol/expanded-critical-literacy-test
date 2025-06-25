import os
import shutil
import re
import json

def fix_jsontype_implementation():
    # Backup the models.py file
    models_path = "./backend/app/models/models.py"
    backup_path = "./backend/app/models/models.py.jsontype.backup"
    
    if os.path.exists(models_path):
        print(f"Backing up models.py to {backup_path}")
        shutil.copy2(models_path, backup_path)
    else:
        print(f"Error: {models_path} not found!")
        return

    # Read the original file
    with open(models_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    print(f"File size: {len(content)} bytes")
    
    # Check if JSONType class exists in the file
    if "class JSONType" not in content:
        print("Error: 'class JSONType' not found in the file!")
        return
    
    # Find the JSONType class definition with a less strict pattern
    jsontype_pattern = re.compile(r'class JSONType\(TypeDecorator\):.*?impl\s*=\s*JSON', re.DOTALL)
    match = jsontype_pattern.search(content)
    
    if not match:
        print("Error: JSONType class definition pattern not matched!")
        # Try to get some context to understand the structure
        idx = content.find("class JSONType")
        if idx >= 0:
            context = content[idx:idx+200]  # Get 200 chars of context
            print(f"Context around JSONType class:\n{context}...")
        return
    
    print(f"Found JSONType class definition at position {match.start()}")
    
    # Replace the entire JSONType class with an improved version
    new_jsontype = '''class JSONType(TypeDecorator):
    impl = JSON
    
    def process_bind_param(self, value, dialect):
        """Convert Python objects to JSON string when saving to DB"""
        if value is not None:
            try:
                # If it's already a JSON string, don't double-encode
                if isinstance(value, str):
                    try:
                        # Check if it's valid JSON and leave it as is
                        json.loads(value)
                        return value
                    except (ValueError, TypeError):
                        # Invalid JSON string, try to encode it
                        return json.dumps(value)
                else:
                    # Python object, serialize to JSON
                    return json.dumps(value)
            except Exception as e:
                logger.error(f"Error serializing value to JSON: {{e}}, value: {{value}}")
                # Return empty list as last resort
                return json.dumps([])
        return value
        
    def process_result_value(self, value, dialect):
        """Convert DB JSON string to Python object when loading from DB"""
        if value is not None:
            try:
                # If it's already a Python object (like a list), return it
                if not isinstance(value, str):
                    return value
                # Otherwise, parse the JSON string
                parsed_value = json.loads(value)
                return parsed_value
            except (ValueError, TypeError) as e:
                logger.error(f"Error deserializing JSON: {{e}}, value: {{value}}")
                # Return empty list for invalid JSON
                return []
        return value'''
    
    # Find a broader pattern for the entire JSONType class
    class_start = content.find("class JSONType(TypeDecorator):")
    if class_start == -1:
        print("Error: Could not find the start of JSONType class!")
        return
    
    # Find the end of the class by looking for the next class definition or the Base declaration
    next_class = content.find("class ", class_start + 10)
    base_decl = content.find("Base = declarative_base()", class_start)
    
    class_end = min(x for x in [next_class, base_decl] if x > 0)
    
    if class_end <= class_start:
        print("Error: Could not determine the end of JSONType class!")
        return
    
    print(f"JSONType class spans from position {class_start} to {class_end}")
    
    # Extract the original class definition for verification
    original_class = content[class_start:class_end].strip()
    print(f"Original class definition (first 100 chars):\n{original_class[:100]}...")
    
    # Create the new content by replacing the entire class
    new_content = content[:class_start] + new_jsontype + content[class_end:]
    
    # Write the updated content back to the file
    try:
        with open(models_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"✓ Updated JSONType implementation in models.py")
        print("Restart the backend server for changes to take effect.")
    except Exception as e:
        print(f"Error writing to file: {e}")

if __name__ == "__main__":
    print("This script will update the JSONType class in models.py to handle both string and non-string JSON values")
    print("A backup will be created at ./backend/app/models/models.py.jsontype.backup")
    fix_jsontype_implementation()
    print("Script completed execution.") 