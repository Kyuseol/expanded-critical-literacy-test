import sqlite3
import json
import sys

def check_questions():
    # Connect to the database
    db_path = "./backend/literacy.db"
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return

    try:
        # Count the total number of questions
        cursor.execute("SELECT COUNT(*) FROM questions")
        total_count = cursor.fetchone()[0]
        print(f"Total questions in database: {total_count}")

        # Get all questions with basic details
        cursor.execute("""
            SELECT id, title, question_type, sub_questions, sources, tags, 
                   created_at, updated_at
            FROM questions 
            ORDER BY id
        """)
        questions = cursor.fetchall()

        if not questions:
            print("No questions found in the database.")
            return

        # Check each question for potential issues
        print("\nAnalyzing each question for potential issues:")
        print("-" * 60)
        
        issues_found = 0
        for q in questions:
            q_id, title, q_type, sub_questions, sources, tags, created_at, updated_at = q
            issues = []

            # Check if question has a title
            if not title or title.strip() == "":
                issues.append("Missing title")

            # Check question type validity
            valid_types = ['mcq', 'essay', 'sentence_selection', 'drag_drop', 'ox_check', 'sentence_highlight']
            if q_type not in valid_types:
                issues.append(f"Invalid question_type: '{q_type}'")

            # Check for JSON parsing issues in sub_questions
            if sub_questions:
                try:
                    parsed_sub_q = json.loads(sub_questions) if isinstance(sub_questions, str) else sub_questions
                    if not isinstance(parsed_sub_q, list):
                        issues.append("sub_questions is not a list")
                except Exception as e:
                    issues.append(f"Invalid sub_questions JSON: {str(e)}")

            # Check for JSON parsing issues in sources
            if sources:
                try:
                    parsed_sources = json.loads(sources) if isinstance(sources, str) else sources
                    if not isinstance(parsed_sources, list):
                        issues.append("sources is not a list")
                except Exception as e:
                    issues.append(f"Invalid sources JSON: {str(e)}")

            # Check for JSON parsing issues in tags
            if tags:
                try:
                    parsed_tags = json.loads(tags) if isinstance(tags, str) else tags
                    if not isinstance(parsed_tags, list):
                        issues.append("tags is not a list")
                except Exception as e:
                    issues.append(f"Invalid tags JSON: {str(e)}")

            # Check type-specific required fields
            if q_type == 'drag_drop':
                cursor.execute("""
                    SELECT drag_items, drop_targets, drag_drop_mapping 
                    FROM questions WHERE id = ?
                """, (q_id,))
                drag_data = cursor.fetchone()
                if drag_data:
                    drag_items, drop_targets, drag_drop_mapping = drag_data
                    if not drag_items:
                        issues.append("Missing drag_items for drag_drop type")
                    if not drop_targets:
                        issues.append("Missing drop_targets for drag_drop type")
            
            elif q_type == 'ox_check':
                cursor.execute("""
                    SELECT ox_statements, ox_answers 
                    FROM questions WHERE id = ?
                """, (q_id,))
                ox_data = cursor.fetchone()
                if ox_data:
                    ox_statements, ox_answers = ox_data
                    if not ox_statements:
                        issues.append("Missing ox_statements for ox_check type")
                    if not ox_answers:
                        issues.append("Missing ox_answers for ox_check type")
            
            elif q_type == 'sentence_highlight':
                cursor.execute("""
                    SELECT text_block, text_sentences, correct_sentences 
                    FROM questions WHERE id = ?
                """, (q_id,))
                highlight_data = cursor.fetchone()
                if highlight_data:
                    text_block, text_sentences, correct_sentences = highlight_data
                    if not text_block and not text_sentences:
                        issues.append("Missing text data for sentence_highlight type")
                    if not correct_sentences:
                        issues.append("Missing correct_sentences for sentence_highlight type")

            # Print question info and issues
            if issues:
                issues_found += 1
                print(f"Question ID {q_id} ({title}) - {len(issues)} issues:")
                for issue in issues:
                    print(f"  - {issue}")
                print()
            else:
                print(f"Question ID {q_id} ({title}) - No issues detected")

        # Summary
        print("-" * 60)
        print(f"Analysis complete: {issues_found} of {len(questions)} questions have issues.")
        
        if issues_found == 0:
            print("\nAll questions appear valid. Other possible causes:")
            print("1. Authentication issues - token expired or invalid")
            print("2. Network connectivity problems with the backend API")
            print("3. Permission issues - user doesn't have admin privileges")
            print("4. Caching issues in the frontend")
            print("5. API response format mismatch between frontend and backend")

    except Exception as e:
        print(f"Error analyzing questions: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    check_questions() 