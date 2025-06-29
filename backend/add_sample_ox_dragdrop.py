import os
import sys
import json
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime

# 프로젝트 루트를 파이썬 경로에 추가
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models.models import Question
from app.db.base import Base

# 데이터베이스 연결
SQLALCHEMY_DATABASE_URL = "sqlite:///./literacy.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

db = SessionLocal()

print('=== OX형 및 드래그앤드롭형 문항 샘플 데이터 추가 ===')

try:
    # 1. OX형 문항 추가
    ox_question = Question(
        title="디지털 리터러시 - OX 체크형 문항",
        stem="다음 디지털 기술에 관한 진술들을 읽고 각각이 옳은지(O) 틀린지(X) 판단하세요.",
        question_type="ox_check",
        difficulty=0.6,
        explanation="디지털 기술의 기본 개념과 활용에 대한 이해를 평가하는 문항입니다.",
        ai_response="디지털 기술은 현대 사회의 필수적인 도구가 되었습니다. 인공지능, 클라우드 컴퓨팅, 빅데이터 등의 기술이 우리 생활에 깊이 스며들어 있으며, 이러한 기술들을 올바르게 이해하고 활용하는 것이 중요합니다.",
        ox_statements=json.dumps([
            {"id": "statement_1", "content": "인공지능은 사람의 뇌를 완전히 모방하여 만들어진다."},
            {"id": "statement_2", "content": "클라우드 컴퓨팅은 인터넷을 통해 컴퓨팅 자원을 제공하는 서비스이다."},
            {"id": "statement_3", "content": "빅데이터는 기존의 데이터베이스로는 처리하기 어려운 대용량의 데이터를 의미한다."},
            {"id": "statement_4", "content": "블록체인 기술은 중앙 관리 기관이 필요하다."}
        ], ensure_ascii=False),
        ox_answers=json.dumps([
            {"statement_id": "statement_1", "is_true": False},  # X - 인공지능이 뇌를 완전히 모방하는 것은 아님
            {"statement_id": "statement_2", "is_true": True},   # O - 클라우드 컴퓨팅의 정의가 맞음
            {"statement_id": "statement_3", "is_true": True},   # O - 빅데이터의 정의가 맞음
            {"statement_id": "statement_4", "is_true": False}   # X - 블록체인은 탈중앙화 기술임
        ], ensure_ascii=False),
        sources=json.dumps([
            {
                "title": "디지털 기술 기초 가이드",
                "content": "인공지능은 사람의 지능을 기계로 구현하려는 기술이지만, 사람의 뇌를 완전히 모방하는 것은 아닙니다. 현재의 AI는 특정 작업에 특화된 협의의 인공지능(ANI)입니다.",
                "source_type": "text"
            },
            {
                "title": "클라우드 컴퓨팅 개론",
                "content": "클라우드 컴퓨팅은 인터넷을 통해 서버, 스토리지, 데이터베이스, 네트워킹, 소프트웨어 등의 컴퓨팅 서비스를 제공하는 방식입니다.",
                "source_type": "text"
            }
        ], ensure_ascii=False),
        tags=json.dumps(["디지털리터러시", "기술이해", "OX체크"], ensure_ascii=False),
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    
    # 2. 드래그앤드롭형 문항 추가
    dragdrop_question = Question(
        title="정보 분류 - 드래그앤드롭형 문항",
        stem="다음 정보 기술 용어들을 올바른 카테고리에 배치하세요.",
        question_type="drag_drop",
        difficulty=0.7,
        explanation="정보 기술 용어를 하드웨어, 소프트웨어, 네트워크 카테고리로 분류하는 문항입니다.",
        ai_response="정보 기술은 크게 하드웨어, 소프트웨어, 네트워크로 구분할 수 있습니다. 하드웨어는 물리적인 장치들을, 소프트웨어는 프로그램과 애플리케이션을, 네트워크는 통신과 연결 기술을 다룹니다.",
        drag_items=json.dumps([
            {"id": "item_1", "content": "CPU (중앙처리장치)", "type": "text"},
            {"id": "item_2", "content": "운영체제 (OS)", "type": "text"},
            {"id": "item_3", "content": "라우터", "type": "text"},
            {"id": "item_4", "content": "메모리 (RAM)", "type": "text"},
            {"id": "item_5", "content": "웹 브라우저", "type": "text"},
            {"id": "item_6", "content": "Wi-Fi", "type": "text"}
        ], ensure_ascii=False),
        drop_targets=json.dumps([
            {"id": "target_hardware", "position": 1, "name": "하드웨어"},
            {"id": "target_software", "position": 2, "name": "소프트웨어"},
            {"id": "target_network", "position": 3, "name": "네트워크"}
        ], ensure_ascii=False),
        drag_drop_mapping=json.dumps([
            {"item_id": "item_1", "target_id": "target_hardware"},  # CPU -> 하드웨어
            {"item_id": "item_2", "target_id": "target_software"},  # OS -> 소프트웨어
            {"item_id": "item_3", "target_id": "target_network"},   # 라우터 -> 네트워크
            {"item_id": "item_4", "target_id": "target_hardware"},  # RAM -> 하드웨어
            {"item_id": "item_5", "target_id": "target_software"},  # 웹브라우저 -> 소프트웨어
            {"item_id": "item_6", "target_id": "target_network"}    # Wi-Fi -> 네트워크
        ], ensure_ascii=False),
        sources=json.dumps([
            {
                "title": "컴퓨터 시스템 구조",
                "content": "컴퓨터 시스템은 하드웨어와 소프트웨어로 구성됩니다. 하드웨어는 CPU, 메모리, 저장장치 등 물리적 구성요소이고, 소프트웨어는 운영체제와 응용프로그램을 포함합니다.",
                "source_type": "text"
            },
            {
                "title": "네트워크 기초",
                "content": "네트워크는 컴퓨터들을 연결하여 데이터를 주고받을 수 있게 하는 시스템입니다. 라우터, 스위치, Wi-Fi 등이 네트워크 구성요소입니다.",
                "source_type": "text"
            }
        ], ensure_ascii=False),
        tags=json.dumps(["정보기술", "분류", "드래그앤드롭"], ensure_ascii=False),
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    
    # 데이터베이스에 추가
    db.add(ox_question)
    db.add(dragdrop_question)
    db.commit()
    
    # 생성된 문항 정보 출력
    db.refresh(ox_question)
    db.refresh(dragdrop_question)
    
    print(f'✅ OX형 문항 추가 완료: ID {ox_question.id}')
    print(f'   제목: {ox_question.title}')
    print(f'   ox_statements: {"설정됨" if ox_question.ox_statements else "없음"}')
    print(f'   ox_answers: {"설정됨" if ox_question.ox_answers else "없음"}')
    
    print(f'\n✅ 드래그앤드롭형 문항 추가 완료: ID {dragdrop_question.id}')
    print(f'   제목: {dragdrop_question.title}')
    print(f'   drag_items: {"설정됨" if dragdrop_question.drag_items else "없음"}')
    print(f'   drop_targets: {"설정됨" if dragdrop_question.drop_targets else "없음"}')
    print(f'   drag_drop_mapping: {"설정됨" if dragdrop_question.drag_drop_mapping else "없음"}')
    
    print('\n🎉 샘플 데이터 추가가 완료되었습니다!')
    
except Exception as e:
    print(f'❌ 오류 발생: {e}')
    import traceback
    traceback.print_exc()
    db.rollback()
    
finally:
    db.close() 