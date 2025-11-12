#!/usr/bin/env python3
"""
평가 답변 저장 상태 확인 스크립트
"""

import sys
import os
sys.path.append('/app')

from app.core.database import SessionLocal
from app.models.models import Answer, Assessment, Question
import json

def check_answers():
    """답변 저장 상태 확인"""
    db = SessionLocal()
    
    try:
        # 최근 평가 확인
        assessment = db.query(Assessment).filter(Assessment.user_id == 1).order_by(Assessment.id.desc()).first()
        
        if assessment:
            print(f"📊 평가 정보")
            print(f"  - 평가 ID: {assessment.id}")
            print(f"  - 제출 시간: {assessment.end_time}")
            print(f"  - 완료 상태: {assessment.is_completed}")
            print(f"  - 총점: {assessment.total_score}")
            
            # 답변 확인
            answers = db.query(Answer).filter(Answer.assessment_id == assessment.id).all()
            print(f"\n📝 저장된 답변")
            print(f"  - 답변 수: {len(answers)}")
            
            for i, answer in enumerate(answers[:10], 1):  # 처음 10개만 출력
                user_answer = answer.user_answer or ""
                if len(user_answer) > 80:
                    user_answer = user_answer[:80] + "..."
                print(f"  {i}. 문항 {answer.question_id}: {user_answer}")
                
            return True
        else:
            print("❌ 평가를 찾을 수 없습니다.")
            return False
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    check_answers() 