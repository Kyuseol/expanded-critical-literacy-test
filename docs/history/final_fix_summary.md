# JSON 파싱 문제 해결 요약

## 문제 개요
어드민 모드에서 문항 관리 페이지 접속 시 다음 오류 발생:
```
문항 로드 실패: 문항 목록을 가져오는 중 오류가 발생했습니다: 500: 문항 조회 중 오류: the JSON object must be str, bytes or bytearray, not list
```

## 원인 분석
이 오류는 Python의 `json.loads()` 함수가 문자열, 바이트 또는 바이트 배열만 인자로 받을 수 있는데, Python 리스트 객체가 전달된 경우 발생합니다. 다음과 같은 원인이 있습니다:

1. SQLAlchemy 모델의 `JSONType` 클래스에서 `process_result_value` 메서드가 DB에서 가져온 값이 이미 Python 객체인 경우를 처리하지 못함
2. 모델의 `*_list` 속성 메서드들이 필드 값이 문자열이 아닌 경우에도 `json.loads()`를 호출하려고 시도함
3. DB에 저장된 일부 JSON 필드가 문자열이 아닌 Python 객체로 처리됨

## 해결 과정

### 1. 데이터베이스 백업 생성
```
copy backend\literacy.db backend\literacy.db.backup
```

### 2. JSONType 클래스 수정
`JSONType` 클래스의 `process_bind_param`와 `process_result_value` 메서드를 다음과 같이 개선:

- `process_bind_param`: 값이 문자열인지 확인하고, 아니면 `json.dumps()`로 직렬화
- `process_result_value`: 값이 이미 Python 객체인 경우 그대로 반환, 문자열이면 `json.loads()`로 파싱

### 3. 모델 속성 메서드 개선
모든 `*_list` 속성 메서드를 다음과 같이 개선:

- 필드 값이 `None`인 경우 빈 리스트 반환
- 필드 값이 문자열인 경우만 `json.loads()`로 파싱
- 필드 값이 이미 리스트인 경우 그대로 반환
- 필드 값이 딕셔너리인 경우 리스트로 래핑하여 반환
- 다른 타입은 빈 리스트 반환
- 모든 예외 상황 철저히 처리

### 4. 서버 재시작
변경사항을 적용하기 위해 백엔드 서버 재시작

## 시도한 접근법
1. `fix_json_format.py`: DB의 JSON 필드가 올바른 형식인지 확인하고 수정
2. `fix_models.py`: 모델의 속성 메서드들을 더 강력하게 개선
3. `fix_jsontype.py`: JSONType 클래스만 직접 수정
4. `fix_direct.py`: 전체 models.py 파일을 수정된 버전으로 교체
5. `fix_simple.py`: JSONType 클래스만 간단히 수정

## 적용된 개선사항
1. JSONType 클래스가 문자열 및 객체 타입 모두 처리 가능
2. 모든 속성 메서드가 모든 데이터 타입에 대해 안전하게 작동 
3. 예외 처리 로직 강화로 오류 발생 시 안전한 값 반환

## 향후 개선 사항
1. SQLite에서 JSON 필드 처리 시 항상 문자열로 저장되도록 보장
2. API 응답에서 데이터 유효성 검사 추가
3. 백엔드 오류 메시지 개선
4. 프론트엔드에서 JSON 파싱 오류 처리 강화

## 테스트 방법
1. 관리자 계정으로 로그인
2. 어드민 모드에서 문항 관리 페이지 접속
3. 문항 목록이 정상적으로 표시되는지 확인 