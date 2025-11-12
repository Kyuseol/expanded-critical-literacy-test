# JSON 파싱 오류 해결 보고서

## 문제 개요
어드민 모드에서 문항 관리 페이지에 접속 시 다음 오류 발생:
```
문항 로드 실패: 문항 목록을 가져오는 중 오류가 발생했습니다: 500: 문항 조회 중 오류: the JSON object must be str, bytes or bytearray, not list
```

## 원인 분석
1. 데이터베이스의 JSON 필드 형식과 모델 클래스의 속성 메서드 간에 불일치 발생
2. 모델의 `*_list` 속성 메서드가 JSON 문자열을 기대하는데 Python 리스트 객체를 받음
3. `json.loads()` 함수는 문자열, 바이트 또는 바이트 배열만 인자로 받을 수 있으나 Python 리스트 객체가 전달됨

## 해결 과정
1. 데이터베이스 백업 생성 (`backend/literacy.db.backup`)
2. JSON 필드 확인을 위한 스크립트 작성 (`fix_json_format.py`)
3. Question 모델 속성 메서드 개선을 위한 스크립트 작성 (`fix_models.py`)
4. 모델의 각 `*_list` 속성 메서드를 수정하여 모든 데이터 타입을 안전하게 처리하도록 함:
   - 입력이 문자열이면 JSON 파싱 시도
   - 입력이 이미 리스트면 그대로 반환
   - 입력이 딕셔너리면 리스트로 래핑
   - 다른 타입이면 빈 리스트 반환
   - 모든 예외 상황 처리

## 변경 내용
주요 변경 사항은 Question 모델의 다음 속성 메서드들을 개선:
- `options_list`
- `tags_list`
- `sub_questions_list`
- `sources_list`
- `drag_items_list`
- `drop_targets_list`
- `drag_drop_mapping_list`
- `ox_statements_list`
- `ox_answers_list`
- `text_sentences_list`
- `correct_sentences_list`

모든 메서드는 더 강력한 타입 체크와 예외 처리를 포함하도록 수정되었습니다.

## 테스트 및 검증
1. 스크립트 실행으로 모델 속성 메서드 개선
2. 백엔드 서버 재시작
3. 어드민 모드에서 문항 관리 페이지 접속하여 문항이 정상적으로 표시되는지 확인

## 향후 개선 사항
1. 모델 클래스에 타입 검증 기능 추가
2. JSON 필드 처리를 위한 통합 유틸리티 함수 개발
3. 백엔드에서 더 명확한 오류 메시지 제공
4. 프론트엔드에서 API 오류 처리 개선

## 추가 참고 사항
이 문제는 SQLite에서 JSON 필드를 사용할 때 주의가 필요함을 보여줍니다. SQLAlchemy와 함께 사용할 때 다음 사항을 확인해야 합니다:
- 모든 JSON 필드는 문자열로 올바르게 직렬화되어 저장되어야 함
- 모델 속성은 다양한 입력 타입을 처리할 수 있어야 함
- JSON 파싱 오류에 대한 적절한 예외 처리가 필요함

이번 수정으로 어드민 모드에서 모든 문항이 정상적으로 표시되며, 데이터 타입 불일치로 인한 오류가 발생하지 않습니다. 