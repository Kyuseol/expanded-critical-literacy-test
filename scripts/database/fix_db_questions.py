import sqlite3
import json
import sys

def fix_questions():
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
            SELECT id, title, question_type, sub_questions, sources, tags
            FROM questions 
            ORDER BY id
        """)
        questions = cursor.fetchall()

        if not questions:
            print("No questions found in the database.")
            return

        fixed_count = 0
        for q in questions:
            q_id, title, q_type, sub_questions, sources, tags = q
            updates_needed = False
            update_fields = {}
            
            print(f"\nProcessing Question ID {q_id} ({title}):")
            
            # Fix sub_questions field
            if sub_questions:
                try:
                    # First try to parse as JSON if it's a string
                    if isinstance(sub_questions, str):
                        parsed_sub_q = json.loads(sub_questions)
                    else:
                        parsed_sub_q = sub_questions
                    
                    # Ensure it's a list
                    if not isinstance(parsed_sub_q, list):
                        print(f"  Converting sub_questions to list: {type(parsed_sub_q)} -> list")
                        if isinstance(parsed_sub_q, dict):
                            parsed_sub_q = [parsed_sub_q]
                        else:
                            parsed_sub_q = []
                        
                        # Serialize back to JSON string
                        update_fields['sub_questions'] = json.dumps(parsed_sub_q)
                        updates_needed = True
                except Exception as e:
                    print(f"  Error with sub_questions, setting to empty list: {str(e)}")
                    update_fields['sub_questions'] = json.dumps([])
                    updates_needed = True
            else:
                # If None or empty, set to empty list
                print("  sub_questions is empty, setting to empty list")
                update_fields['sub_questions'] = json.dumps([])
                updates_needed = True
                
            # Fix sources field
            if sources:
                try:
                    # First try to parse as JSON if it's a string
                    if isinstance(sources, str):
                        parsed_sources = json.loads(sources)
                    else:
                        parsed_sources = sources
                    
                    # Ensure it's a list
                    if not isinstance(parsed_sources, list):
                        print(f"  Converting sources to list: {type(parsed_sources)} -> list")
                        if isinstance(parsed_sources, dict):
                            parsed_sources = [parsed_sources]
                        else:
                            parsed_sources = []
                        
                        # Serialize back to JSON string
                        update_fields['sources'] = json.dumps(parsed_sources)
                        updates_needed = True
                except Exception as e:
                    print(f"  Error with sources, setting to empty list: {str(e)}")
                    update_fields['sources'] = json.dumps([])
                    updates_needed = True
            else:
                # If None or empty, set to empty list
                print("  sources is empty, setting to empty list")
                update_fields['sources'] = json.dumps([])
                updates_needed = True
                
            # Fix tags field
            if tags:
                try:
                    # First try to parse as JSON if it's a string
                    if isinstance(tags, str):
                        parsed_tags = json.loads(tags)
                    else:
                        parsed_tags = tags
                    
                    # Ensure it's a list
                    if not isinstance(parsed_tags, list):
                        print(f"  Converting tags to list: {type(parsed_tags)} -> list")
                        if isinstance(parsed_tags, dict):
                            parsed_tags = [parsed_tags]
                        else:
                            parsed_tags = []
                        
                        # Serialize back to JSON string
                        update_fields['tags'] = json.dumps(parsed_tags)
                        updates_needed = True
                except Exception as e:
                    print(f"  Error with tags, setting to empty list: {str(e)}")
                    update_fields['tags'] = json.dumps([])
                    updates_needed = True
            else:
                # If None or empty, set to empty list
                print("  tags is empty, setting to empty list")
                update_fields['tags'] = json.dumps([])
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
        print(f"Error fixing questions: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    # Check for --auto flag
    auto_fix = "--auto" in sys.argv
    
    if auto_fix:
        print("Automatic fix mode enabled - applying fixes without confirmation.")
        fix_questions()
    else:
        # Add safety prompt
        print("This script will fix JSON formatting issues in the questions table.")
        print("It's recommended to back up your database before proceeding.")
        confirm = input("Do you want to continue? (yes/no): ")
        
        if confirm.lower() == 'yes':
            fix_questions()
        else:
            print("Operation cancelled.") 