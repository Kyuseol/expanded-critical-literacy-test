import sqlite3
import json

# Connect to the database
db_path = "./backend/literacy.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    # Query question ID 6 specifically
    cursor.execute("""
        SELECT 
            id, title, question_type, stem, options, sub_questions,
            text_block, text_sentences, highlight_instruction,
            ai_response, sources
        FROM questions 
        WHERE id = 6
    """)
    
    question = cursor.fetchone()
    
    if question:
        (q_id, title, question_type, stem, options, sub_questions, 
         text_block, text_sentences, highlight_instruction, ai_response, sources) = question
        
        print(f"📋 Question ID: {q_id}")
        print(f"📝 Title: {title}")
        print(f"🏷️ Main question_type: {question_type}")
        print(f"📄 Stem: {stem}")
        
        print(f"\n🎯 text_block: {'Yes' if text_block else 'No'}")
        if text_block:
            print(f"   Content: {text_block[:100]}...")
            
        print(f"📝 text_sentences: {'Yes' if text_sentences else 'No'}")
        if text_sentences:
            try:
                parsed_sentences = json.loads(text_sentences)
                print(f"   Count: {len(parsed_sentences) if isinstance(parsed_sentences, list) else 'Not a list'}")
            except:
                print(f"   Raw: {text_sentences[:100]}...")
                
        print(f"🔍 highlight_instruction: {'Yes' if highlight_instruction else 'No'}")
        if highlight_instruction:
            print(f"   Content: {highlight_instruction}")
        
        print(f"🤖 ai_response: {'Yes' if ai_response else 'No'}")
        if ai_response:
            print(f"   Content: {ai_response[:100]}...")
        
        # Check options
        print(f"\n✅ Options: {'Yes' if options else 'No'}")
        if options:
            try:
                parsed_options = json.loads(options)
                if isinstance(parsed_options, list):
                    print(f"   Count: {len(parsed_options)}")
                    for i, option in enumerate(parsed_options):
                        print(f"   Option {i+1}: {option[:50]}...")
                else:
                    print(f"   Not a list: {type(parsed_options)}")
            except json.JSONDecodeError:
                print(f"   Raw: {options[:100]}...")
        
        # Check sub_questions
        print(f"\n❌ sub_questions: {'Yes' if sub_questions else 'No'}")
        if sub_questions:
            try:
                parsed_sub_questions = json.loads(sub_questions)
                print(f"   Count: {len(parsed_sub_questions) if isinstance(parsed_sub_questions, list) else 'Not a list'}")
            except:
                print(f"   Raw: {sub_questions[:100]}...")
        
        # Check sources
        print(f"\n❌ sources: {'Yes' if sources else 'No'}")
        if sources:
            try:
                parsed_sources = json.loads(sources)
                print(f"   Count: {len(parsed_sources) if isinstance(parsed_sources, list) else 'Not a list'}")
            except:
                print(f"   Raw: {sources[:100]}...")
                
    else:
        print("Question ID 6 not found")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    conn.close()

print("\n✅ Question 6 check completed!") 