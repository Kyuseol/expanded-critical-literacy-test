import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json
import re
from collections import Counter

# DB 연결
db = SessionLocal()

def detailed_duplicate_analysis(text, question_id):
    """상세 중복 분석"""
    if not text:
        return {}
    
    print(f'\n🔍 {question_id} 상세 분석 (텍스트 길이: {len(text)}자)')
    
    # 1. 줄별 분석
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    significant_lines = [line for line in lines if len(line) > 15]
    
    line_counter = Counter(significant_lines)
    duplicate_lines = {line: count for line, count in line_counter.items() if count > 1}
    
    # 2. 문장별 분석 (마침표, 느낌표, 물음표 기준)
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 30]
    
    sentence_counter = Counter(sentences)
    duplicate_sentences = {sentence: count for sentence, count in sentence_counter.items() if count > 1}
    
    # 3. 단어/구문 패턴 분석 (20자 이상 문자열)
    words = re.findall(r'\S+(?:\s+\S+){2,}', text)  # 3단어 이상 연속 구문
    long_phrases = [phrase for phrase in words if len(phrase) > 20]
    
    phrase_counter = Counter(long_phrases)
    duplicate_phrases = {phrase: count for phrase, count in phrase_counter.items() if count > 1}
    
    # 결과 출력
    total_duplicates = len(duplicate_lines) + len(duplicate_sentences) + len(duplicate_phrases)
    
    if total_duplicates > 0:
        print(f'🚨 중복 발견! (총 {total_duplicates}건)')
        
        if duplicate_lines:
            print(f'\n📝 중복된 줄 ({len(duplicate_lines)}건):')
            for i, (line, count) in enumerate(duplicate_lines.items(), 1):
                print(f'  {i}. [{count}회] {line[:120]}{"..." if len(line) > 120 else ""}')
        
        if duplicate_sentences:
            print(f'\n💬 중복된 문장 ({len(duplicate_sentences)}건):')
            for i, (sentence, count) in enumerate(duplicate_sentences.items(), 1):
                print(f'  {i}. [{count}회] {sentence[:120]}{"..." if len(sentence) > 120 else ""}')
        
        if duplicate_phrases:
            print(f'\n🔤 중복된 구문 ({len(duplicate_phrases)}건):')
            for i, (phrase, count) in enumerate(duplicate_phrases.items(), 1):
                print(f'  {i}. [{count}회] {phrase[:120]}{"..." if len(phrase) > 120 else ""}')
    else:
        print('✅ 중복 없음')
    
    return {
        'lines': duplicate_lines,
        'sentences': duplicate_sentences, 
        'phrases': duplicate_phrases,
        'total_count': total_duplicates
    }

def check_html_structure(text, question_id):
    """HTML 구조 검사"""
    print(f'\n🏗️ {question_id} HTML 구조 검사')
    
    # 태그 균형 검사
    common_tags = ['div', 'p', 'table', 'tr', 'td', 'th', 'head', 'body', 'html']
    issues = []
    
    for tag in common_tags:
        open_count = text.count(f'<{tag}')
        close_count = text.count(f'</{tag}>')
        if open_count != close_count:
            issues.append(f'{tag.upper()}: 시작 {open_count}개, 종료 {close_count}개')
    
    if issues:
        print('⚠️ 태그 불균형:')
        for issue in issues:
            print(f'  - {issue}')
    else:
        print('✅ 태그 균형 정상')
    
    # HTML 특수 패턴 검사
    if '<!DOCTYPE' in text:
        print('📄 완전한 HTML 문서')
    
    table_count = text.count('<table')
    if table_count > 0:
        print(f'📊 테이블 {table_count}개 포함')
    
    return issues

# 문항 데이터 로드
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
                'sub_question_index': i,
                'question_number': len(individual_questions) + 1
            })

print('=== 포괄적 HTML 중복 검사 ===')

# HTML 포함 문항들만 필터링
html_questions = []
for i, item in enumerate(individual_questions):
    if '<' in item['stem'] and '>' in item['stem']:
        item['question_number'] = i + 1
        html_questions.append(item)

print(f'HTML 포함 문항: {len(html_questions)}개')

# 각 HTML 문항에 대해 상세 분석
duplicate_summary = []

for item in html_questions:
    question_num = item['question_number']
    individual_id = item['id']
    title = item['title']
    stem = item['stem']
    
    print(f'\n{"="*80}')
    print(f'[문항 {question_num}번] ID: {individual_id} - {title}')
    
    # 중복 분석
    duplicate_result = detailed_duplicate_analysis(stem, individual_id)
    
    # HTML 구조 검사
    html_issues = check_html_structure(stem, individual_id)
    
    if duplicate_result['total_count'] > 0:
        duplicate_summary.append({
            'question_num': question_num,
            'id': individual_id,
            'title': title,
            'duplicate_count': duplicate_result['total_count'],
            'duplicates': duplicate_result
        })

# 최종 요약
print(f'\n{"="*80}')
print('=== 최종 중복 문제 요약 ===')

if duplicate_summary:
    print(f'🚨 중복 문제 발견: {len(duplicate_summary)}개 문항')
    for item in duplicate_summary:
        print(f'- 문항 {item["question_num"]}번 ({item["id"]}): {item["duplicate_count"]}건 중복')
else:
    print('✅ 모든 HTML 문항에서 중복 없음')

db.close() 