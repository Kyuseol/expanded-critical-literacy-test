import sqlite3
import json

# Connect to the database
db_path = "./backend/literacy.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Query all questions with all relevant fields
    cursor.execute("""
        SELECT 
            id, title, question_type, stem, options, sub_questions,
            text_block, text_sentences, highlight_instruction,
            ai_response, sources
        FROM questions 
        ORDER BY id
    """)
    
    questions = cursor.fetchall()
    
    print(f"Found {len(questions)} questions in the database")
    print("=" * 100)
    
    for q in questions:
        (q_id, title, question_type, stem, options, sub_questions, 
         text_block, text_sentences, highlight_instruction, ai_response, sources) = q
        
        print(f"\n📋 Question ID: {q_id}")
        print(f"📝 Title: {title}")
        print(f"🏷️ Main question_type: {question_type}")
        print(f"📄 Stem: {stem[:100] if stem else 'None'}...")
        print(f"🎯 Has text_block: {'Yes' if text_block else 'No'}")
        print(f"📝 Has text_sentences: {'Yes' if text_sentences else 'No'}")
        print(f"🔍 Has highlight_instruction: {'Yes' if highlight_instruction else 'No'}")
        print(f"🤖 Has ai_response: {'Yes' if ai_response else 'No'}")
        
        # Check options
        if options:
            try:
                parsed_options = json.loads(options)
                print(f"✅ Options: {len(parsed_options) if isinstance(parsed_options, list) else 'Not a list'}")
                if isinstance(parsed_options, list) and len(parsed_options) > 0:
                    print(f"   - Option 1: {parsed_options[0][:50] if parsed_options[0] else 'Empty'}...")
            except json.JSONDecodeError:
                print(f"❌ Options (raw): {options[:50]}...")
        else:
            print("❌ No options")
        
        # Check sub_questions
        if sub_questions:
            try:
                parsed_sub_questions = json.loads(sub_questions)
                print(f"✅ sub_questions: {len(parsed_sub_questions) if isinstance(parsed_sub_questions, list) else 'Not a list'}")
                if isinstance(parsed_sub_questions, list):
                    for i, sq in enumerate(parsed_sub_questions):
                        if isinstance(sq, dict):
                            sq_type = sq.get('question_type', 'unknown')
                            sq_stem = sq.get('stem', '')[:30] + "..." if sq.get('stem') else 'No stem'
                            sq_options = sq.get('options', [])
                            print(f"   Sub-Q {i+1}: {sq_type} | {sq_stem} | {len(sq_options) if sq_options else 0} options")
            except json.JSONDecodeError:
                print(f"❌ sub_questions (raw): {sub_questions[:50]}...")
        else:
            print("❌ No sub_questions")
        
        # Check sources
        if sources:
            try:
                parsed_sources = json.loads(sources)
                print(f"✅ sources: {len(parsed_sources) if isinstance(parsed_sources, list) else 'Not a list'}")
            except json.JSONDecodeError:
                print(f"❌ sources (raw): {sources[:50]}...")
        else:
            print("❌ No sources")
        
        print("-" * 50)
    
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()

print("\n✅ Database structure check completed!") 