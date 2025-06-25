import sqlite3
import json
import sys
import os
import shutil

def fix_models():
    # Backup the models.py file
    models_path = "./backend/app/models/models.py"
    backup_path = "./backend/app/models/models.py.backup"
    
    if os.path.exists(models_path):
        print(f"Backing up models.py to {backup_path}")
        shutil.copy2(models_path, backup_path)
    else:
        print(f"Error: {models_path} not found!")
        return
    
    # Read the original file
    with open(models_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix each property method
    property_methods = [
        'options_list', 'tags_list', 'sub_questions_list', 'sources_list',
        'drag_items_list', 'drop_targets_list', 'drag_drop_mapping_list',
        'ox_statements_list', 'ox_answers_list', 
        'text_sentences_list', 'correct_sentences_list'
    ]
    
    # Find and fix patterns for all properties
    for method in property_methods:
        # Get field name (remove '_list' suffix)
        field = method[:-5]
        
        # Generate new property method code with proper escaping for the docstring
        new_method = f'''
    @property
    def {method}(self) -> Optional[PyList[Any]]:
        """Return {field} as a Python list"""
        if self.{field} is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.{field}, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.{field})
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing {field} JSON string: {{e}}, value: {{self.{field}}}")
                    return []
            elif isinstance(self.{field}, (list, tuple, set)):
                # It's already a list-like object
                return list(self.{field})
            elif isinstance(self.{field}, dict):
                # It's a dict, wrap in a list
                return [self.{field}]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected {field} type: {{type(self.{field})}}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing {field}: {{e}}, value: {{self.{field}}}")
            return []
'''
        
        # Find the start of property method in the content
        prop_start = content.find(f"@property\n    def {method}")
        if prop_start == -1:
            print(f"Warning: Couldn't find {method} property in models.py")
            continue
            
        # Find the end of property method
        next_method_idx = content.find("@property", prop_start + 10)
        if next_method_idx == -1:
            # Last property in the file
            prop_end = content.find("class ", prop_start)
        else:
            prop_end = next_method_idx
            
        # Replace the property method with the new one
        content = content[:prop_start] + new_method + content[prop_end:]
    
    # Write back the fixed content
    with open(models_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✓ Updated models.py with improved property methods")
    print("Restart the backend server for changes to take effect.")

if __name__ == "__main__":
    print("This script will update the Question model in models.py")
    print("A backup will be created at ./backend/app/models/models.py.backup")
    
    # Check for --auto flag
    if "--auto" in sys.argv:
        print("Automatic fix mode enabled - applying fixes without confirmation.")
        fix_models()
    else:
        # Prompt for confirmation
        confirm = input("Do you want to continue? (yes/no): ")
        if confirm.lower() == 'yes':
            fix_models()
        else:
            print("Operation cancelled.") 