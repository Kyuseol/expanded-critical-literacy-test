-- 리터러시 평가 시스템 문항 데이터 삽입 스크립트
-- 중복 삽입 방지: ON CONFLICT DO NOTHING

-- 과학 분야 문항 (ID: 10)
INSERT INTO questions (
    id, title, stem, question_type, difficulty, explanation, ai_response, 
    sub_questions, sources, options, correct_answer, ox_statements, ox_answers,
    drag_items, drop_targets, drag_drop_mapping, text_block, text_sentences,
    highlight_instruction, correct_sentences, created_at, updated_at
) VALUES (
    10,
    '과학 분야',
    '지구 온난화와 메탄 가스에 대해 알려주세요.',
    'mcq',
    0.5,
    '지구 온난화는 인간 활동으로 인한 온실가스 증가로 발생하는 현상입니다.',
    '지구 온난화는 대기 중 온실가스 농도 증가로 인해 지구 평균 기온이 상승하는 현상입니다. 메탄(CH₄)은 이산화탄소보다 온실효과가 약 25배 강한 온실가스로, 주로 농업, 축산업, 폐기물 처리 과정에서 발생합니다. 메탄은 대기 중에서 약 9년간 머물며, 지구 온난화에 상당한 영향을 미칩니다.',
    '[
        {
            "stem": "메탄 가스가 지구 온난화에 미치는 영향으로 옳은 것은?",
            "question_type": "mcq",
            "options": ["이산화탄소보다 온실효과가 약 25배 강하다", "대기 중에 100년 이상 머문다", "주로 화석연료 연소에서 발생한다", "온실효과가 거의 없다"],
            "correct_answer": "이산화탄소보다 온실효과가 약 25배 강하다",
            "difficulty": 0.5,
            "explanation": "메탄은 이산화탄소보다 온실효과가 약 25배 강한 온실가스입니다."
        },
        {
            "stem": "위 인공 텍스트의 출처에 대해 신뢰성을 평가한 것으로 적절하지 않은 것은?",
            "question_type": "ox_check",
            "ox_statements": [
                "출처 1: 인터넷 뉴스로 매체의 신뢰성을 담보하기 어렵지만, 기사 내용이 구체적이고 전문적인 용어를 사용하고 있어 어느 정도 신뢰할 수 있다.",
                "출처 2: 개인 블로그이므로 매체의 신뢰성을 담보하기 어렵고, 내용도 개인적 의견이 많이 포함되어 있어 신뢰하기 어렵다.",
                "출처 3: 인터넷 사이트로 매체의 신뢰성이 전제되지 않지만, 과학적 데이터와 연구 결과를 바탕으로 한 내용이므로 신뢰할 수 있다."
            ],
            "ox_answers": [true, false, true],
            "difficulty": 0.6,
            "explanation": "출처의 신뢰성은 매체의 종류뿐만 아니라 내용의 질과 근거도 고려해야 합니다."
        },
        {
            "stem": "다음 중 메탄 가스의 주요 배출원이 아닌 것은?",
            "question_type": "drag_drop",
            "drag_items": ["농업", "축산업", "폐기물 처리", "태양광 발전"],
            "drop_targets": ["주요 배출원", "주요 배출원이 아님"],
            "drag_drop_mapping": {
                "농업": "주요 배출원",
                "축산업": "주요 배출원", 
                "폐기물 처리": "주요 배출원",
                "태양광 발전": "주요 배출원이 아님"
            },
            "difficulty": 0.4,
            "explanation": "태양광 발전은 청정에너지로 메탄 가스를 배출하지 않습니다."
        },
        {
            "stem": "지구 온난화 대응 방안으로 적절한 것을 모두 선택하세요.",
            "question_type": "mcq",
            "options": ["신재생에너지 확대", "에너지 효율성 향상", "탄소 포집 기술 개발", "모든 것"],
            "correct_answer": "모든 것",
            "difficulty": 0.3,
            "explanation": "지구 온난화 대응을 위해서는 다각도의 접근이 필요합니다."
        }
    ]',
    '[
        {
            "title": "기후변화 전문 웹사이트",
            "content": "메탄(CH₄)은 강력한 온실가스로, 이산화탄소보다 지구온난화 잠재력이 25배 높습니다. 대기 중 체류 기간은 약 9년으로 이산화탄소보다 짧지만, 단기적으로 기후변화에 미치는 영향이 큽니다.",
            "source_type": "web"
        },
        {
            "title": "환경부 온실가스 통계",
            "content": "우리나라 메탄 배출량은 전체 온실가스 배출량의 약 3.4%를 차지합니다. 주요 배출원은 농업(벼재배, 축산) 64%, 폐기물 28%, 에너지 8% 순입니다.",
            "source_type": "government"
        },
        {
            "title": "IPCC 기후변화 보고서",
            "content": "메탄 농도는 산업혁명 이후 250% 증가했으며, 현재 대기 중 농도는 1.9ppm입니다. 메탄 배출량 감축은 단기 기후목표 달성을 위한 핵심 과제입니다.",
            "source_type": "research"
        }
    ]',
    NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
    NOW(), NOW()
) ON CONFLICT (id) DO NOTHING;

-- 사회 분야 문항 (ID: 11)
INSERT INTO questions (
    id, title, stem, question_type, difficulty, explanation, ai_response, 
    sub_questions, sources, created_at, updated_at
) VALUES (
    11,
    '사회 분야',
    '지니계수와 소득불평등에 대해 알려주세요.',
    'mcq',
    0.5,
    '지니계수는 소득분배의 불평등 정도를 나타내는 지표입니다.',
    '지니계수(Gini Coefficient)는 소득분배의 불평등 정도를 측정하는 대표적인 지표입니다. 0에서 1 사이의 값을 가지며, 0에 가까울수록 평등하고 1에 가까울수록 불평등합니다. 우리나라의 지니계수는 OECD 평균보다 낮은 편이지만, 고령화와 함께 점진적으로 상승하는 추세입니다.',
    '[
        {
            "stem": "지니계수에 대한 설명으로 옳은 것은?",
            "question_type": "mcq",
            "options": ["0에 가까울수록 불평등하다", "1에 가까울수록 평등하다", "0에서 1 사이의 값을 갖는다", "소득 수준을 나타낸다"],
            "correct_answer": "0에서 1 사이의 값을 갖는다",
            "difficulty": 0.4,
            "explanation": "지니계수는 0(완전평등)에서 1(완전불평등) 사이의 값을 갖습니다."
        },
        {
            "stem": "우리나라 소득불평등의 특징을 서술하세요.",
            "question_type": "constructed_response",
            "correct_answer": "OECD 평균보다 낮지만 고령화로 인해 점진적 상승 추세",
            "difficulty": 0.6,
            "explanation": "한국의 지니계수는 상대적으로 낮으나 고령화 등으로 상승하고 있습니다."
        },
        {
            "stem": "소득분배 정책의 효과성을 높이는 방안은?",
            "question_type": "mcq",
            "options": ["교육 기회 확대", "사회보장제도 강화", "일자리 창출", "모든 것"],
            "correct_answer": "모든 것",
            "difficulty": 0.5,
            "explanation": "소득분배 개선을 위해서는 종합적인 정책 접근이 필요합니다."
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
            "difficulty": 0.7,
            "explanation": "처음 세 문장은 소득불평등의 원인이고, 마지막 문장은 해결 방안입니다."
        }
    ]',
    '[
        {
            "title": "한국개발연구원 경제정보센터",
            "content": "2022년 기준 우리나라 가계 지니계수는 0.333으로 OECD 평균(0.31)보다 약간 높지만, 미국(0.39)이나 일본(0.34)보다는 낮은 수준입니다.",
            "source_type": "research"
        },
        {
            "title": "통계청 가계금융복지조사",
            "content": "소득 상위 20%가 전체 소득의 45.5%를 차지하고, 하위 20%는 7.6%를 차지하여 소득분배 불평등이 존재합니다.",
            "source_type": "government"
        },
        {
            "title": "OECD 소득분배 데이터베이스",
            "content": "한국의 지니계수는 1990년대 이후 점진적으로 상승하는 추세를 보이며, 이는 고령화와 노동시장 이중구조 등이 주요 원인으로 분석됩니다.",
            "source_type": "international"
        }
    ]',
    NOW(), NOW()
) ON CONFLICT (id) DO NOTHING;

-- 인문 분야 문항 (ID: 12)
INSERT INTO questions (
    id, title, stem, question_type, difficulty, explanation, ai_response, 
    sub_questions, sources, created_at, updated_at
) VALUES (
    12,
    '인문 분야',
    '조선 후기 실학자 정약용의 주요 저작과 그의 사회적 특징에 대해 알려주세요.',
    'mcq',
    0.5,
    '정약용은 조선 후기 대표적인 실학자로 다산이라는 호로 유명합니다.',
    '정약용(1762-1836)은 조선 후기의 대표적인 실학자로, 다산(茶山)이라는 호로 잘 알려져 있습니다. 그는 실용적이고 개혁적인 사상을 바탕으로 『목민심서』, 『경세유표』, 『흠흠신서』 등 500여 권의 방대한 저작을 남겼습니다. 특히 지방 행정 개혁, 토지제도 개선, 형법 개혁 등을 통해 조선 사회의 근본적 변화를 추구했습니다.',
    '[
        {
            "stem": "정약용의 대표적인 저작이 아닌 것은?",
            "question_type": "mcq",
            "options": ["목민심서", "경세유표", "흠흠신서", "성호사설"],
            "correct_answer": "성호사설",
            "difficulty": 0.4,
            "explanation": "성호사설은 이익의 저작이고, 나머지는 정약용의 대표 저작입니다."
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
            "difficulty": 0.6,
            "explanation": "신분제 비판과 능력 중심 인재 등용은 정약용의 핵심 개혁 사상입니다."
        },
        {
            "stem": "정약용이 추구한 사회 개혁의 목표를 서술하세요.",
            "question_type": "constructed_response",
            "correct_answer": "실용적이고 합리적인 사회 개혁을 통한 민생 안정과 국가 발전",
            "difficulty": 0.7,
            "explanation": "정약용은 실학 정신에 바탕한 실용적 개혁을 통해 백성의 삶을 개선하고자 했습니다."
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
            "difficulty": 0.5,
            "explanation": "마과회통은 정약용의 저작이 아닙니다."
        }
    ]',
    '[
        {
            "title": "한국민족문화대백과사전",
            "content": "정약용(丁若鏞, 1762~1836)은 조선 후기의 문신·학자로, 실학을 집대성한 인물입니다. 자는 미용(美鏞)·송보(頌甫), 호는 다산(茶山)·사암(舍菴)·여유당(與猶堂) 등입니다.",
            "source_type": "encyclopedia"
        },
        {
            "title": "실학연구 학술지",
            "content": "정약용의 개혁 사상은 크게 정치 개혁, 경제 개혁, 사회 개혁으로 나눌 수 있으며, 특히 지방 행정 개혁과 토지제도 개선에 중점을 두었습니다.",
            "source_type": "academic"
        },
        {
            "title": "조선시대사 연구소",
            "content": "다산의 저작은 총 503권 254책에 이르며, 이 중 목민심서·경세유표·흠흠신서가 일표이서(一表二書)로 불리는 대표작입니다.",
            "source_type": "research"
        }
    ]',
    NOW(), NOW()
) ON CONFLICT (id) DO NOTHING;

-- 문항 수 확인 쿼리
SELECT 
    COUNT(*) as total_questions,
    COUNT(CASE WHEN title = '과학 분야' THEN 1 END) as science,
    COUNT(CASE WHEN title = '사회 분야' THEN 1 END) as social,
    COUNT(CASE WHEN title = '인문 분야' THEN 1 END) as humanities
FROM questions;

COMMIT; 