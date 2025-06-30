import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json
import re

# DB 연결
db = SessionLocal()

def analyze_duplicates_in_text(text):
    """텍스트 내 중복 분석"""
    if not text:
        return {}
    
    # 줄별 분리하여 분석
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    
    # 문장별 분리하여 분석 (마침표, 느낌표, 물음표 기준)
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 20]
    
    # 줄 중복 검사
    line_counts = {}
    for line in lines:
        if len(line) > 20:  # 20자 이상인 의미있는 라인만 검사
            line_counts[line] = line_counts.get(line, 0) + 1
    
    # 문장 중복 검사
    sentence_counts = {}
    for sentence in sentences:
        if len(sentence) > 30:  # 30자 이상인 의미있는 문장만 검사
            sentence_counts[sentence] = sentence_counts.get(sentence, 0) + 1
    
    # 중복 결과
    duplicates = {
        'lines': {line: count for line, count in line_counts.items() if count > 1},
        'sentences': {sentence: count for sentence, count in sentence_counts.items() if count > 1}
    }
    
    return duplicates

# individual questions 생성
questions = db.query(Question).all()
individual_questions = []

for q in questions:
    sub_questions_data = []
    if q.sub_questions:
        try:
            if isinstance(q.sub_questions, str):
                sub_questions_data = json.loads(q.sub_questions)
            else:
                sub_questions_data = q.sub_questions
        except:
            pass
    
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

print('=== 상세 중복 검사 ===')

for i, item in enumerate(individual_questions):
    question_num = i + 1
    individual_id = item['id']
    title = item['title']
    stem = item['stem']
    
    # 6번과 12번 문항에 대해서만 상세 분석
    if question_num == 6 or question_num == 12:
        print(f'\n[문항 {question_num}번] ID: {individual_id} - {title}')
        print(f'Stem 길이: {len(stem)} 문자')
        
        # 중복 분석
        duplicates = analyze_duplicates_in_text(stem)
        
        if duplicates['lines'] or duplicates['sentences']:
            print('🚨 중복 발견!')
            
            if duplicates['lines']:
                print('\n📝 중복된 줄:')
                for line, count in duplicates['lines'].items():
                    print(f'  [{count}회] {line[:150]}...')
            
            if duplicates['sentences']:
                print('\n💬 중복된 문장:')
                for sentence, count in duplicates['sentences'].items():
                    print(f'  [{count}회] {sentence[:150]}...')
        else:
            print('✅ 중복 없음')
        
        # HTML 태그 검사
        has_html = '<' in stem and '>' in stem
        print(f'HTML 포함: {has_html}')
        
        if has_html:
            # 태그 균형 검사
            common_tags = ['div', 'p', 'table', 'tr', 'td', 'th', 'head', 'body']
            for tag in common_tags:
                open_count = stem.count(f'<{tag}')
                close_count = stem.count(f'</{tag}>')
                if open_count != close_count:
                    print(f'⚠️ {tag.upper()} 태그 불균형: 시작 {open_count}개, 종료 {close_count}개')
        
        print('\n' + '='*80)

# 전체 문항에서 HTML이 있는 문항들 요약
print('\n=== HTML 포함 문항 요약 ===')
html_questions = []
for i, item in enumerate(individual_questions):
    if '<' in item['stem'] and '>' in item['stem']:
        html_questions.append((i+1, item['id'], item['title']))

for q_num, q_id, q_title in html_questions:
    print(f'문항 {q_num}번: {q_id} - {q_title}')

db.close() 