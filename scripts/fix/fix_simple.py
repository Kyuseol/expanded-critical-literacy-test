"""
This script creates a new JSONType class that handles both string and object inputs.
"""

import os
import shutil
import re

def fix_jsontype():
    # Path to the models.py file
    models_path = "./backend/app/models/models.py"
    backup_path = models_path + ".simple.bak"
    
    # Create backup
    print(f"Creating backup at {backup_path}")
    shutil.copy2(models_path, backup_path)
    
    # New JSONType class implementation
    new_jsontype = """
# Custom JSON type that ensures proper serialization/deserialization
class JSONType(TypeDecorator):
    impl = JSON
    
    def process_bind_param(self, value, dialect):
        \"\"\"Convert Python objects to JSON string when saving to DB\"\"\"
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
                logger.error(f"Error serializing value to JSON: {e}, value: {value}")
                # Return empty list as last resort
                return json.dumps([])
        return value
        
    def process_result_value(self, value, dialect):
        \"\"\"Convert DB JSON string to Python object when loading from DB\"\"\"
        if value is not None:
            try:
                # If it's already a Python object (like a list), return it
                if not isinstance(value, str):
                    return value
                # Otherwise, parse the JSON string
                parsed_value = json.loads(value)
                return parsed_value
            except (ValueError, TypeError) as e:
                logger.error(f"Error deserializing JSON: {e}, value: {value}")
                # Return empty list for invalid JSON
                return []
        return value
"""
    
    # Read the original file
    with open(models_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the JSONType class section
    jsontype_pattern = re.compile(r'# Custom JSON type.*?class JSONType\(TypeDecorator\):.*?return value\s*\n', re.DOTALL)
    match = jsontype_pattern.search(content)
    
    if not match:
        print("JSONType class not found in the expected format")
        # Find the class declaration at least
        class_decl = re.search(r'class JSONType\(TypeDecorator\):', content)
        if class_decl:
            print(f"Found class declaration at position {class_decl.start()}")
            # Get some context
            start = max(0, class_decl.start() - 50)
            end = min(len(content), class_decl.start() + 200)
            print(f"Context: {content[start:end]}")
        else:
            print("Could not find class JSONType declaration")
        return
    
    print(f"Found JSONType class from position {match.start()} to {match.end()}")
    
    # Replace the class
    modified_content = content.replace(match.group(0), new_jsontype)
    
    # Write the modified content back to the file
    with open(models_path, 'w', encoding='utf-8') as f:
        f.write(modified_content)
    
    print("Successfully replaced JSONType class")
    print("Restart the backend server for changes to take effect")

if __name__ == "__main__":
    print("This script will fix the JSONType class in models.py")
    fix_jsontype() 