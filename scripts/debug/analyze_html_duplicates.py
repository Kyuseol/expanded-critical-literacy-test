import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json

# DB 연결
db = SessionLocal()

# individual questions 생성 로직
questions = db.query(Question).all()
individual_questions = []

for q in questions:
    # JSON 파싱
    sub_questions_data = []
    if q.sub_questions:
        try:
            if isinstance(q.sub_questions, str):
                sub_questions_data = json.loads(q.sub_questions)
            else:
                sub_questions_data = q.sub_questions
        except:
            pass
    
    # 하위 문항이 있는 경우 개별 문항으로 분리
    if sub_questions_data and len(sub_questions_data) > 0:
        for i, sub_q in enumerate(sub_questions_data):
            individual_id = f'{q.id}-{i+1}'
            stem = sub_q.get('stem', '')
            
            individual_questions.append({
                'id': individual_id,
                'title': q.title,
                'stem': stem,
                'original_id': q.id,
                'sub_question_index': i
            })

print('=== 개별 문항 순서 및 HTML 중복 분석 ===')

for i, item in enumerate(individual_questions):
    question_num = i + 1
    individual_id = item['id']
    title = item['title']
    stem = item['stem']
    
    print(f'\n[문항 {question_num}번] ID: {individual_id} - {title}')
    
    # 6번과 12번 문항 특별 분석
    if question_num == 6 or question_num == 12:
        print(f'🎯 중점 분석 대상 문항')
        print(f'Stem 길이: {len(stem)} 문자')
        
        # HTML 태그 존재 여부
        has_html = '<' in stem and '>' in stem
        print(f'HTML 포함: {has_html}')
        
        if has_html:
            # 중복 검사 - 동일한 문장이나 구문이 여러 번 나타나는지 확인
            lines = [line.strip() for line in stem.split('\n') if line.strip()]
            line_counts = {}
            for line in lines:
                if len(line) > 30:  # 30자 이상인 의미있는 라인만 검사
                    line_counts[line] = line_counts.get(line, 0) + 1
            
            # 중복된 라인 찾기
            duplicates = {line: count for line, count in line_counts.items() if count > 1}
            
            if duplicates:
                print('🚨 중복된 내용 발견:')
                for dup_line, count in duplicates.items():
                    print(f'  [{count}회 반복] {dup_line[:100]}...')
            else:
                print('✅ 중복 내용 없음')
            
            # HTML 구조 검사
            if 'DOCTYPE' in stem:
                print('📄 완전한 HTML 문서 구조')
            
            div_open = stem.count('<div')
            div_close = stem.count('</div>')
            if div_open != div_close:
                print(f'⚠️ DIV 태그 불균형: 시작 {div_open}개, 종료 {div_close}개')
            
            p_open = stem.count('<p')
            p_close = stem.count('</p>')
            if p_open != p_close:
                print(f'⚠️ P 태그 불균형: 시작 {p_open}개, 종료 {p_close}개')
                
            # stem 내용 샘플 출력 (처음 800자)
            print('\n📝 Stem 내용 샘플:')
            print(stem[:800])
            print('...' if len(stem) > 800 else '')

db.close() 