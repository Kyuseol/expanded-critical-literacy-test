#!/usr/bin/env python3
"""
Render PostgreSQL에 자동으로 문항 데이터를 삽입하는 스크립트
"""
import json
import psycopg2
from datetime import datetime

def auto_seed_questions():
    """문항 데이터 자동 삽입"""
    
    # 하드코딩된 DATABASE_URL
    database_url = 'postgresql://literacy_user:ZXSJiIHXFWhwKZ81CcCrlnmyognDKMnk@dpg-d1h7uc7fte5s739eg7v0-a.singapore-postgres.render.com/literacy_db_0b84'
    
    print('🌱 문항 데이터 자동 삽입')
    print('=' * 50)
    
    try:
        # 데이터베이스 연결
        print("📡 데이터베이스 연결 중...")
        conn = psycopg2.connect(database_url)
        cursor = conn.cursor()
        
        print("✅ 연결 성공!")
        
        # 현재 문항 수 확인
        cursor.execute("SELECT COUNT(*) FROM questions;")
        current_count = cursor.fetchone()[0]
        print(f"📊 현재 문항 수: {current_count}개")
        
        # 문항 데이터 정의 (간소화)
        questions_data = [
            {
                'id': 10,
                'title': '과학 분야',
                'stem': '지구 온난화와 메탄 가스에 대해 알려주세요.',
                'question_type': 'mcq',
                'difficulty': 0.5,
                'explanation': '지구 온난화는 인간 활동으로 인한 온실가스 증가로 발생하는 현상입니다.',
                'ai_response': '지구 온난화는 대기 중 온실가스 농도 증가로 인해 지구 평균 기온이 상승하는 현상입니다. 메탄(CH₄)은 이산화탄소보다 온실효과가 약 25배 강한 온실가스로, 주로 농업, 축산업, 폐기물 처리 과정에서 발생합니다.',
                'sub_questions': json.dumps([
                    {
                        "stem": "메탄 가스가 지구 온난화에 미치는 영향으로 옳은 것은?",
                        "question_type": "mcq",
                        "options": ["이산화탄소보다 온실효과가 약 25배 강하다", "대기 중에 100년 이상 머문다", "주로 화석연료 연소에서 발생한다", "온실효과가 거의 없다"],
                        "correct_answer": "이산화탄소보다 온실효과가 약 25배 강하다",
                        "difficulty": 0.5
                    },
                    {
                        "stem": "위 인공 텍스트의 출처에 대해 신뢰성을 평가한 것으로 적절하지 않은 것은?",
                        "question_type": "ox_check",
                        "ox_statements": [
                            "출처 1: 인터넷 뉴스로 매체의 신뢰성을 담보하기 어렵지만, 기사 내용이 구체적이고 전문적인 용어를 사용하고 있어 어느 정도 신뢰할 수 있다.",
                            "출처 2: 개인 블로그이므로 매체의 신뢰성을 담보하기 어렵고, 내용도 개인적 의견이 많이 포함되어 있어 신뢰하기 어렵다.",
                            "출처 3: 인터넷 사이트로 매체의 신뢰성이 전제되지 않지만, 과학적 데이터와 연구 결과를 바탕으로 한 내용이므로 신뢰할 수 있다."
                        ],
                        "ox_answers": [True, False, True],
                        "difficulty": 0.6
                    },
                    {
                        "stem": "다음 중 메탄 가스의 주요 배출원이 아닌 것은?",
                        "question_type": "drag_drop",
                        "drag_items": ["농업", "축산업", "폐기물 처리", "태양광 발전"],
                        "drop_targets": ["주요 배출원", "주요 배출원이 아님"],
                        "difficulty": 0.4
                    },
                    {
                        "stem": "지구 온난화 대응 방안으로 적절한 것을 모두 선택하세요.",
                        "question_type": "mcq",
                        "options": ["신재생에너지 확대", "에너지 효율성 향상", "탄소 포집 기술 개발", "모든 것"],
                        "correct_answer": "모든 것",
                        "difficulty": 0.3
                    }
                ], ensure_ascii=False),
                'sources': json.dumps([
                    {
                        "title": "기후변화 전문 웹사이트",
                        "content": "메탄(CH₄)은 강력한 온실가스로, 이산화탄소보다 지구온난화 잠재력이 25배 높습니다.",
                        "source_type": "web"
                    },
                    {
                        "title": "환경부 온실가스 통계",
                        "content": "우리나라 메탄 배출량은 전체 온실가스 배출량의 약 3.4%를 차지합니다.",
                        "source_type": "government"
                    },
                    {
                        "title": "IPCC 기후변화 보고서",
                        "content": "메탄 농도는 산업혁명 이후 250% 증가했으며, 현재 대기 중 농도는 1.9ppm입니다.",
                        "source_type": "research"
                    }
                ], ensure_ascii=False)
            },
            {
                'id': 11,
                'title': '사회 분야',
                'stem': '지니계수와 소득불평등에 대해 알려주세요.',
                'question_type': 'mcq',
                'difficulty': 0.5,
                'explanation': '지니계수는 소득분배의 불평등 정도를 나타내는 지표입니다.',
                'ai_response': '지니계수(Gini Coefficient)는 소득분배의 불평등 정도를 측정하는 대표적인 지표입니다. 0에서 1 사이의 값을 가지며, 0에 가까울수록 평등하고 1에 가까울수록 불평등합니다.',
                'sub_questions': json.dumps([
                    {
                        "stem": "지니계수에 대한 설명으로 옳은 것은?",
                        "question_type": "mcq",
                        "options": ["0에 가까울수록 불평등하다", "1에 가까울수록 평등하다", "0에서 1 사이의 값을 갖는다", "소득 수준을 나타낸다"],
                        "correct_answer": "0에서 1 사이의 값을 갖는다",
                        "difficulty": 0.4
                    },
                    {
                        "stem": "우리나라 소득불평등의 특징을 서술하세요.",
                        "question_type": "constructed_response",
                        "correct_answer": "OECD 평균보다 낮지만 고령화로 인해 점진적 상승 추세",
                        "difficulty": 0.6
                    },
                    {
                        "stem": "소득분배 정책의 효과성을 높이는 방안은?",
                        "question_type": "mcq",
                        "options": ["교육 기회 확대", "사회보장제도 강화", "일자리 창출", "모든 것"],
                        "correct_answer": "모든 것",
                        "difficulty": 0.5
                    },
                    {
                        "stem": "다음 글에서 소득불평등 원인에 해당하는 문장을 선택하세요.",
                        "question_type": "sentence_highlight",
                        "text_block": "기술 발전으로 숙련 노동자와 비숙련 노동자 간 임금 격차가 확대되고 있습니다. 교육 기회의 차이도 소득 격차로 이어집니다. 글로벌화로 인한 경쟁 심화도 한 요인입니다. 정부의 재분배 정책이 중요한 역할을 합니다.",
                        "text_sentences": [
                            "기술 발전으로 숙련 노동자와 비숙련 노동자 간 임금 격차가 확대되고 있습니다.",
                            "교육 기회의 차이도 소득 격차로 이어집니다.",
                            "글로벌화로 인한 경쟁 심화도 한 요인입니다.",
                            "정부의 재분배 정책이 중요한 역할을 합니다."
                        ],
                        "highlight_instruction": "소득불평등의 원인을 나타내는 문장들을 선택하세요.",
                        "correct_sentences": [0, 1, 2],
                        "difficulty": 0.7
                    }
                ], ensure_ascii=False),
                'sources': json.dumps([
                    {
                        "title": "한국개발연구원 경제정보센터",
                        "content": "2022년 기준 우리나라 가계 지니계수는 0.333으로 OECD 평균보다 약간 높습니다.",
                        "source_type": "research"
                    },
                    {
                        "title": "통계청 가계금융복지조사",
                        "content": "소득 상위 20%가 전체 소득의 45.5%를 차지하고, 하위 20%는 7.6%를 차지합니다.",
                        "source_type": "government"
                    },
                    {
                        "title": "OECD 소득분배 데이터베이스",
                        "content": "한국의 지니계수는 1990년대 이후 점진적으로 상승하는 추세를 보입니다.",
                        "source_type": "international"
                    }
                ], ensure_ascii=False)
            },
            {
                'id': 12,
                'title': '인문 분야',
                'stem': '조선 후기 실학자 정약용의 주요 저작과 그의 사회적 특징에 대해 알려주세요.',
                'question_type': 'mcq',
                'difficulty': 0.5,
                'explanation': '정약용은 조선 후기 대표적인 실학자로 다산이라는 호로 유명합니다.',
                'ai_response': '정약용(1762-1836)은 조선 후기의 대표적인 실학자로, 다산(茶山)이라는 호로 잘 알려져 있습니다. 『목민심서』, 『경세유표』, 『흠흠신서』 등 500여 권의 방대한 저작을 남겼습니다.',
                'sub_questions': json.dumps([
                    {
                        "stem": "정약용의 대표적인 저작이 아닌 것은?",
                        "question_type": "mcq",
                        "options": ["목민심서", "경세유표", "흠흠신서", "성호사설"],
                        "correct_answer": "성호사설",
                        "difficulty": 0.4
                    },
                    {
                        "stem": "다음 글에서 정약용의 개혁 사상을 보여주는 부분을 선택하세요.",
                        "question_type": "sentence_highlight",
                        "text_block": "정약용은 전통적인 신분제를 비판했습니다. 능력에 따른 인재 등용을 주장했습니다. 농업 기술 발전에도 관심을 가졌습니다. 유교 경전 해석에도 새로운 관점을 제시했습니다.",
                        "text_sentences": [
                            "정약용은 전통적인 신분제를 비판했습니다.",
                            "능력에 따른 인재 등용을 주장했습니다.",
                            "농업 기술 발전에도 관심을 가졌습니다.",
                            "유교 경전 해석에도 새로운 관점을 제시했습니다."
                        ],
                        "highlight_instruction": "정약용의 개혁적 사상을 보여주는 문장들을 선택하세요.",
                        "correct_sentences": [0, 1],
                        "difficulty": 0.6
                    },
                    {
                        "stem": "정약용이 추구한 사회 개혁의 목표를 서술하세요.",
                        "question_type": "constructed_response",
                        "correct_answer": "실용적이고 합리적인 사회 개혁을 통한 민생 안정과 국가 발전",
                        "difficulty": 0.7
                    },
                    {
                        "stem": "다음 중 정약용의 저작에서 다루는 내용을 올바르게 연결한 것을 모두 선택하세요.",
                        "question_type": "sentence_highlight", 
                        "text_block": "목민심서는 지방 관리의 자세를 다룹니다. 경세유표는 국가 경영 방안을 제시합니다. 흠흠신서는 형법 개혁을 논합니다. 마과회통은 의학 지식을 정리합니다.",
                        "text_sentences": [
                            "목민심서는 지방 관리의 자세를 다룹니다.",
                            "경세유표는 국가 경영 방안을 제시합니다.",
                            "흠흠신서는 형법 개혁을 논합니다.",
                            "마과회통은 의학 지식을 정리합니다."
                        ],
                        "highlight_instruction": "정약용의 저작과 내용이 올바르게 연결된 것을 선택하세요.",
                        "correct_sentences": [0, 1, 2],
                        "difficulty": 0.5
                    }
                ], ensure_ascii=False),
                'sources': json.dumps([
                    {
                        "title": "한국민족문화대백과사전",
                        "content": "정약용(丁若鏞, 1762~1836)은 조선 후기의 문신·학자로, 실학을 집대성한 인물입니다.",
                        "source_type": "encyclopedia"
                    },
                    {
                        "title": "실학연구 학술지",
                        "content": "정약용의 개혁 사상은 크게 정치 개혁, 경제 개혁, 사회 개혁으로 나눌 수 있습니다.",
                        "source_type": "academic"
                    },
                    {
                        "title": "조선시대사 연구소",
                        "content": "다산의 저작은 총 503권 254책에 이르며, 목민심서·경세유표·흠흠신서가 대표작입니다.",
                        "source_type": "research"
                    }
                ], ensure_ascii=False)
            }
        ]
        
        # 데이터 삽입
        print(f"\n🌱 {len(questions_data)}개 문항 삽입 중...")
        
        insert_sql = """
        INSERT INTO questions (
            id, title, stem, question_type, difficulty, explanation, ai_response, 
            sub_questions, sources, created_at, updated_at
        ) VALUES (
            %(id)s, %(title)s, %(stem)s, %(question_type)s, %(difficulty)s, 
            %(explanation)s, %(ai_response)s, %(sub_questions)s, %(sources)s, 
            NOW(), NOW()
        ) ON CONFLICT (id) DO UPDATE SET
            title = EXCLUDED.title,
            stem = EXCLUDED.stem,
            question_type = EXCLUDED.question_type,
            difficulty = EXCLUDED.difficulty,
            explanation = EXCLUDED.explanation,
            ai_response = EXCLUDED.ai_response,
            sub_questions = EXCLUDED.sub_questions,
            sources = EXCLUDED.sources,
            updated_at = NOW();
        """
        
        success_count = 0
        for i, question in enumerate(questions_data, 1):
            try:
                cursor.execute(insert_sql, question)
                print(f"   ✅ 문항 {i}/{len(questions_data)}: {question['title']}")
                success_count += 1
            except Exception as e:
                print(f"   ❌ 문항 {i} 실패: {str(e)[:100]}...")
        
        # 커밋
        conn.commit()
        
        # 최종 확인
        cursor.execute("SELECT COUNT(*) FROM questions;")
        final_count = cursor.fetchone()[0]
        
        print(f"\n🎉 삽입 완료!")
        print(f"   📊 삽입된 문항: {success_count}/{len(questions_data)}개")
        print(f"   📊 총 문항 수: {final_count}개")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return False

if __name__ == "__main__":
    success = auto_seed_questions()
    
    if success:
        print("\n" + "="*60)
        print("🎉 성공! 이제 API를 확인해보세요:")
        print("📱 https://expanded-critical-literacy-test.onrender.com/api/assessment/questions")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("❌ 실패. 다른 방법을 시도해주세요.")
        print("="*60) 