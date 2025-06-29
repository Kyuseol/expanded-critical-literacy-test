#!/usr/bin/env python3
"""
기존 문항들의 구조 확인 스크립트
"""

import os
import sys
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 프로젝트 루트를 Python 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models.models import Question
from app.core.config import settings

def check_existing_questions():
    """기존 문항들의 구조 확인"""
    
    # 데이터베이스 연결
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # 모든 문항 조회
        questions = db.query(Question).all()
        print(f"🔍 총 {len(questions)}개의 문항 발견")
        
        for i, q in enumerate(questions, 1):
            print(f"\n📋 문항 {i} (ID: {q.id})")
            print(f"  제목: {q.title}")
            print(f"  유형: {q.question_type}")
            print(f"  ox_statements: {type(q.ox_statements)} - {q.ox_statements}")
            print(f"  ox_answers: {type(q.ox_answers)} - {q.ox_answers}")
            print(f"  drag_items: {type(q.drag_items)} - {q.drag_items}")
            print(f"  drop_targets: {type(q.drop_targets)} - {q.drop_targets}")
            
            # JSON 파싱 시도
            try:
                if q.ox_statements:
                    ox_statements_parsed = json.loads(q.ox_statements) if isinstance(q.ox_statements, str) else q.ox_statements
                    print(f"  ox_statements 파싱 성공: {len(ox_statements_parsed) if isinstance(ox_statements_parsed, list) else 'not list'}")
                
                if q.ox_answers:
                    ox_answers_parsed = json.loads(q.ox_answers) if isinstance(q.ox_answers, str) else q.ox_answers
                    print(f"  ox_answers 파싱 성공: {len(ox_answers_parsed) if isinstance(ox_answers_parsed, list) else 'not list'}")
                    
                if q.drop_targets:
                    drop_targets_parsed = json.loads(q.drop_targets) if isinstance(q.drop_targets, str) else q.drop_targets
                    print(f"  drop_targets 파싱 성공: {len(drop_targets_parsed) if isinstance(drop_targets_parsed, list) else 'not list'}")
                    if isinstance(drop_targets_parsed, list) and len(drop_targets_parsed) > 0:
                        first_target = drop_targets_parsed[0]
                        print(f"    첫 번째 타겟에 name 필드 있음: {'name' in first_target if isinstance(first_target, dict) else 'not dict'}")
                        
            except Exception as e:
                print(f"  JSON 파싱 오류: {e}")
    
    finally:
        db.close()

if __name__ == "__main__":
    check_existing_questions() 