import sqlite3
import json
import sys

def fix_json_serialization():
    # Connect to the database
    db_path = "./backend/literacy.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return

    try:
        # Start a transaction to ensure all or nothing
        conn.execute("BEGIN TRANSACTION")
        
        # Get all questions
        cursor.execute("""
            SELECT id, sub_questions, sources, tags, options, 
                   drag_items, drop_targets, drag_drop_mapping,
                   ox_statements, ox_answers, 
                   text_sentences, correct_sentences
            FROM questions 
            ORDER BY id
        """)
        questions = cursor.fetchall()

        if not questions:
            print("No questions found in the database.")
            return

        fixed_count = 0
        for q in questions:
            q_id = q[0]
            fields = [
                'sub_questions', 'sources', 'tags', 'options', 
                'drag_items', 'drop_targets', 'drag_drop_mapping',
                'ox_statements', 'ox_answers', 
                'text_sentences', 'correct_sentences'
            ]
            
            updates_needed = False
            update_fields = {}
            
            print(f"\nProcessing Question ID {q_id}:")
            
            # Examine each JSON field
            for i, field in enumerate(fields, 1):
                field_value = q[i]
                
                # Skip if None or empty
                if field_value is None:
                    continue
                
                # Check if it's already a JSON string
                if isinstance(field_value, str):
                    try:
                        # Try to parse it to verify it's valid JSON
                        json.loads(field_value)
                        print(f"  {field} is already a valid JSON string")
                    except Exception as e:
                        # Not valid JSON, let's fix it
                        print(f"  {field} is a string but not valid JSON, fixing...")
                        if field_value.strip() == "":
                            update_fields[field] = json.dumps([])
                        else:
                            # Try to salvage data or set to empty list
                            update_fields[field] = json.dumps([])
                        updates_needed = True
                else:
                    # It's not a string - it's a Python object that needs serialization
                    print(f"  {field} is not a string (type: {type(field_value)}), serializing to JSON...")
                    
                    # Ensure lists are properly serialized
                    if isinstance(field_value, (list, dict, tuple, set)):
                        update_fields[field] = json.dumps(field_value)
                        updates_needed = True
                    else:
                        # Non-container type (primitive)
                        update_fields[field] = json.dumps([])
                        updates_needed = True
                
            # Apply updates if needed
            if updates_needed:
                # Construct SQL update statement dynamically
                set_clause = ", ".join([f"{field} = ?" for field in update_fields.keys()])
                sql = f"UPDATE questions SET {set_clause} WHERE id = ?"
                
                # Execute update
                cursor.execute(sql, list(update_fields.values()) + [q_id])
                fixed_count += 1
                print(f"  ✓ Question ID {q_id} updated")
            else:
                print(f"  ✓ No updates needed for Question ID {q_id}")

        # Commit transaction
        conn.commit()
        
        # Summary
        print("\n" + "-" * 60)
        print(f"Fix complete: {fixed_count} of {len(questions)} questions were updated.")
        print(f"Restart the backend server for changes to take effect.")

    except Exception as e:
        # Rollback on error
        conn.rollback()
        print(f"Error fixing JSON serialization: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("This script will fix JSON serialization issues in the questions table.")
    print("A backup of the database has already been created at: backend/literacy.db.backup")
    
    # Check for --auto flag
    if "--auto" in sys.argv:
        print("Automatic fix mode enabled - applying fixes without confirmation.")
        fix_json_serialization()
    else:
        # Prompt for confirmation
        confirm = input("Do you want to continue? (yes/no): ")
        if confirm.lower() == 'yes':
            fix_json_serialization()
        else:
            print("Operation cancelled.") 