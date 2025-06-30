#!/usr/bin/env python3
"""
로컬 SQLite 데이터베이스의 모든 문항 정보를 상세히 분석하는 스크립트
"""
import sqlite3
import json
from typing import Dict, List

def analyze_local_database():
    """로컬 데이터베이스의 모든 정보를 상세히 분석합니다."""
    try:
        conn = sqlite3.connect('literacy.db')
        cursor = conn.cursor()
        
        # 모든 문항 조회
        cursor.execute('SELECT * FROM questions')
        columns = [description[0] for description in cursor.description]
        questions = cursor.fetchall()
        
        print("📊 로컬 데이터베이스 전체 분석")
        print("=" * 60)
        print(f"총 문항 수: {len(questions)}")
        print(f"컬럼 수: {len(columns)}")
        print(f"컬럼 목록: {', '.join(columns)}")
        print()
        
        total_individual_questions = 0
        
        for i, question_data in enumerate(questions, 1):
            question_dict = dict(zip(columns, question_data))
            
            print(f"📄 문항 {i}: {question_dict['title']}")
            print(f"   ID: {question_dict['id']}")
            print(f"   타입: {question_dict['question_type']}")
            print(f"   난이도: {question_dict.get('difficulty', 'N/A')}")
            
            # 하위 문항 분석
            sub_questions_raw = question_dict.get('sub_questions')
            if sub_questions_raw:
                try:
                    if isinstance(sub_questions_raw, str):
                        sub_questions = json.loads(sub_questions_raw)
                    else:
                        sub_questions = sub_questions_raw
                    
                    if isinstance(sub_questions, list) and len(sub_questions) > 0:
                        print(f"   하위 문항 수: {len(sub_questions)}")
                        total_individual_questions += len(sub_questions)
                        
                        for j, sub_q in enumerate(sub_questions, 1):
                            if isinstance(sub_q, dict):
                                print(f"     {j}. {sub_q.get('stem', 'N/A')[:50]}...")
                                print(f"        타입: {sub_q.get('question_type', 'N/A')}")
                            else:
                                print(f"     {j}. {str(sub_q)[:50]}...")
                    else:
                        print(f"   하위 문항: 없음")
                        total_individual_questions += 1
                except (json.JSONDecodeError, TypeError) as e:
                    print(f"   하위 문항 파싱 오류: {e}")
                    total_individual_questions += 1
            else:
                print(f"   하위 문항: 없음")
                total_individual_questions += 1
            
            # 출처 정보 분석
            sources_raw = question_dict.get('sources')
            if sources_raw:
                try:
                    if isinstance(sources_raw, str):
                        sources = json.loads(sources_raw)
                    else:
                        sources = sources_raw
                    
                    if isinstance(sources, list) and len(sources) > 0:
                        print(f"   출처 수: {len(sources)}")
                        for k, source in enumerate(sources, 1):
                            if isinstance(source, dict):
                                title = source.get('title', 'N/A')
                                content_preview = source.get('content', '')[:30] + '...' if source.get('content') else 'N/A'
                                print(f"     출처 {k}: {title} - {content_preview}")
                            else:
                                print(f"     출처 {k}: {str(source)[:50]}...")
                    else:
                        print(f"   출처: 없음")
                except (json.JSONDecodeError, TypeError) as e:
                    print(f"   출처 파싱 오류: {e}")
            else:
                print(f"   출처: 없음")
            
            # AI 응답 확인
            ai_response = question_dict.get('ai_response')
            if ai_response:
                ai_preview = ai_response[:50] + '...' if len(ai_response) > 50 else ai_response
                print(f"   AI 응답: {ai_preview}")
            else:
                print(f"   AI 응답: 없음")
            
            print()
        
        print("=" * 60)
        print(f"🎯 총 개별 문항 수: {total_individual_questions}")
        print("   (상위 문항의 하위 문항들을 모두 센 개수)")
        
        conn.close()
        return questions, columns
        
    except Exception as e:
        print(f"❌ 데이터베이스 분석 오류: {e}")
        return None, None

def export_full_database_structure():
    """전체 데이터베이스 구조를 파일로 출력합니다."""
    try:
        conn = sqlite3.connect('literacy.db')
        cursor = conn.cursor()
        
        # 모든 문항 조회
        cursor.execute('SELECT * FROM questions')
        columns = [description[0] for description in cursor.description]
        questions = cursor.fetchall()
        
        # JSON 파일로 출력
        export_data = []
        for question_data in questions:
            question_dict = dict(zip(columns, question_data))
            
            # JSON 필드들 파싱
            json_fields = [
                'options', 'tags', 'sub_questions', 'sources', 'drag_items',
                'drop_targets', 'drag_drop_mapping', 'ox_statements', 'ox_answers',
                'text_sentences', 'correct_sentences'
            ]
            
            for field in json_fields:
                field_value = question_dict.get(field)
                if field_value and isinstance(field_value, str):
                    try:
                        question_dict[field] = json.loads(field_value)
                    except json.JSONDecodeError:
                        # JSON 파싱 실패 시 그대로 유지
                        pass
            
            export_data.append(question_dict)
        
        # JSON 파일로 저장
        with open('local_database_export.json', 'w', encoding='utf-8') as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 데이터베이스 구조를 'local_database_export.json' 파일로 출력했습니다.")
        
        conn.close()
        return export_data
        
    except Exception as e:
        print(f"❌ 데이터베이스 출력 오류: {e}")
        return None

def main():
    """메인 실행 함수"""
    print("🔍 로컬 데이터베이스 상세 분석")
    print()
    
    # 1. 상세 분석
    questions, columns = analyze_local_database()
    
    if questions:
        # 2. 전체 구조 출력
        print("\n📤 데이터베이스 구조 출력 중...")
        export_data = export_full_database_structure()
        
        if export_data:
            print(f"✅ 총 {len(export_data)}개 문항의 상세 정보가 출력되었습니다.")

if __name__ == "__main__":
    main() 