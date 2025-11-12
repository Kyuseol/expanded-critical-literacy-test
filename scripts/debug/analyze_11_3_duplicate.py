import sys
sys.path.append('/app')
from app.db.base import SessionLocal
from app.models.models import Question
import json
import re

# DB 연결
db = SessionLocal()

def analyze_exact_duplicates(text, question_id):
    """정확한 중복 분석 - 연속된 중복 내용을 찾습니다"""
    if not text:
        return {}
    
    print(f'\n🔍 {question_id} 중복 분석 (텍스트 길이: {len(text)}자)')
    
    # 1. 완전히 동일한 연속 텍스트 블록 찾기
    lines = text.split('\n')
    duplicate_blocks = []
    
    # 10줄 이상의 연속 블록 중복 검사
    for i in range(len(lines) - 10):
        block1 = '\n'.join(lines[i:i+10])
        for j in range(i+10, len(lines) - 10):
            block2 = '\n'.join(lines[j:j+10])
            if block1.strip() and block2.strip() and block1.strip() == block2.strip():
                duplicate_blocks.append({
                    'block': block1[:100] + '...',
                    'first_pos': i,
                    'second_pos': j,
                    'length': 10
                })
                print(f'🚨 10줄 블록 중복 발견: 라인 {i+1}~{i+10} vs 라인 {j+1}~{j+10}')
                print(f'   내용: {block1[:100]}...')
                break
    
    # 2. 5줄 이상의 연속 블록 중복 검사
    for i in range(len(lines) - 5):
        block1 = '\n'.join(lines[i:i+5])
        for j in range(i+5, len(lines) - 5):
            block2 = '\n'.join(lines[j:j+5])
            if block1.strip() and block2.strip() and block1.strip() == block2.strip():
                duplicate_blocks.append({
                    'block': block1[:100] + '...',
                    'first_pos': i,
                    'second_pos': j,
                    'length': 5
                })
                print(f'🚨 5줄 블록 중복 발견: 라인 {i+1}~{i+5} vs 라인 {j+1}~{j+5}')
                print(f'   내용: {block1[:100]}...')
                break
    
    # 3. 문장 레벨 중복 검사 (100자 이상)
    sentences = re.split(r'[.!?]\s*', text)
    long_sentences = [s.strip() for s in sentences if len(s.strip()) > 100]
    
    sentence_duplicates = []
    for i, sent1 in enumerate(long_sentences):
        for j, sent2 in enumerate(long_sentences[i+1:], i+1):
            if sent1 == sent2:
                sentence_duplicates.append({
                    'sentence': sent1[:150] + '...',
                    'first_pos': i,
                    'second_pos': j
                })
                print(f'🚨 긴 문장 중복 발견 (위치 {i} vs {j}):')
                print(f'   {sent1[:150]}...')
    
    return {
        'block_duplicates': duplicate_blocks,
        'sentence_duplicates': sentence_duplicates,
        'total_duplicates': len(duplicate_blocks) + len(sentence_duplicates)
    }

def show_content_structure(text, question_id):
    """텍스트 구조를 시각화합니다"""
    print(f'\n📊 {question_id} 내용 구조:')
    
    lines = text.split('\n')
    print(f'전체 라인 수: {len(lines)}')
    
    # HTML 태그 분포
    html_tags = re.findall(r'<[^>]+>', text)
    tag_counts = {}
    for tag in html_tags:
        tag_name = tag.split()[0].replace('</', '').replace('<', '').replace('>', '')
        tag_counts[tag_name] = tag_counts.get(tag_name, 0) + 1
    
    print('HTML 태그 분포:')
    for tag, count in sorted(tag_counts.items()):
        print(f'  {tag}: {count}개')
    
    # 내용 섹션 구분
    sections = []
    current_section = []
    section_start = 0
    
    for i, line in enumerate(lines):
        if line.strip():
            if not current_section:
                section_start = i
            current_section.append(line)
        else:
            if current_section:
                sections.append({
                    'start': section_start,
                    'end': i-1,
                    'length': len(current_section),
                    'first_line': current_section[0][:100] + '...' if len(current_section[0]) > 100 else current_section[0]
                })
                current_section = []
    
    if current_section:
        sections.append({
            'start': section_start,
            'end': len(lines)-1,
            'length': len(current_section),
            'first_line': current_section[0][:100] + '...' if len(current_section[0]) > 100 else current_section[0]
        })
    
    print(f'\n섹션 구조 (총 {len(sections)}개 섹션):')
    for i, section in enumerate(sections):
        print(f'  섹션 {i+1}: 라인 {section["start"]+1}~{section["end"]+1} ({section["length"]}줄)')
        print(f'    시작: {section["first_line"]}')

# 특정 문항들 분석
questions = db.query(Question).all()

target_questions = [
    {'id': 12, 'sub_index': 1, 'description': '인문 분야 문항 12-2 (문항 6번)'},
    {'id': 11, 'sub_index': 3, 'description': '사회 분야 문항 11-4 (문항 12번)'}
]

print('=== 문제 문항 정밀 분석 ===')

for target in target_questions:
    print(f'\n{"="*80}')
    print(f'🎯 분석 대상: {target["description"]}')
    
    # 해당 문항 조회
    question = db.query(Question).filter(Question.id == target['id']).first()
    if not question:
        print(f'❌ 문항 ID {target["id"]}를 찾을 수 없습니다.')
        continue
    
    try:
        if isinstance(question.sub_questions, str):
            sub_questions_data = json.loads(question.sub_questions)
        else:
            sub_questions_data = question.sub_questions
            
        if not sub_questions_data or target['sub_index'] >= len(sub_questions_data):
            print(f'❌ 하위 문항 인덱스 {target["sub_index"]}가 유효하지 않습니다.')
            continue
        
        # 현재 stem 가져오기
        current_stem = sub_questions_data[target['sub_index']].get('stem', '')
        
        if not current_stem:
            print('❌ stem이 비어있습니다.')
            continue
        
        # 내용 구조 분석
        show_content_structure(current_stem, f'{target["id"]}-{target["sub_index"]+1}')
        
        # 중복 분석
        duplicate_result = analyze_exact_duplicates(current_stem, f'{target["id"]}-{target["sub_index"]+1}')
        
        if duplicate_result['total_duplicates'] > 0:
            print(f'\n🚨 총 {duplicate_result["total_duplicates"]}건의 중복 발견!')
        else:
            print('\n✅ 명확한 중복 없음')
            
        # stem 샘플 출력 (구조 파악용)
        print(f'\n📝 Stem 샘플 (처음 500자):')
        print(current_stem[:500])
        print('...\n')
        
        print(f'📝 Stem 끝부분 (마지막 500자):')
        print(current_stem[-500:])
            
    except Exception as e:
        print(f'❌ 처리 중 오류: {e}')

db.close() 