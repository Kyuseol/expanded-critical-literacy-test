# 문장 하이라이트 문항 패치 노트 (2025-05-01)

## 1. 문제 개요

문장 하이라이트 유형 문항 사용 중 다음과 같은 오류가 발생했습니다:

1. "Objects are not valid as a React child" 오류가 UI에 표시됨
2. 선택한 문장 인덱스를 서버에 저장 시 422(Unprocessable Entity) API 오류 발생
3. 하위 문항 중 문장 하이라이트 유형에서 선택 내용이 저장되지 않는 문제

## 2. 문제 원인

1. **객체-문자열 변환 오류**: 
   - 컴포넌트에서 오류 객체나 복잡한 객체가 문자열 컨텍스트에서 렌더링될 때 적절한 변환이 이루어지지 않음
   - SentenceHighlight 컴포넌트의 safeString 함수가 객체를 빈 문자열로만 변환

2. **API 데이터 형식 불일치**:
   - 백엔드 API는 문장 인덱스를 특정 형식(문자열 또는 쉼표로 구분된 문자열)으로 기대하는데, 프론트엔드는 배열 형태로 전송
   - 하위 문항에서는 highlight_indices 필드와 함께 user_answer 필드가 필요했으나 누락됨

3. **예외 처리 부족**:
   - API 오류 응답 시 상세 로깅이 부족하여 디버깅이 어려움
   - 객체 직렬화 과정에서 예외 발생 시 적절한 대응 코드 부재

## 3. 변경 사항

### 3.1. SentenceHighlight.jsx 컴포넌트 개선

1. **향상된 safeString 함수**:
   ```javascript
   const safeString = (val) => {
     if (val === null || val === undefined) return '';
     if (typeof val === 'object') {
       // Error objects or other objects - return empty string instead of throwing
       try {
         return JSON.stringify(val);
       } catch (e) {
         console.warn('Failed to stringify object:', e);
         return '';
       }
     }
     return String(val);
   };
   ```

2. **오류 상태 관리 추가**:
   - 오류 발생 시 Alert 컴포넌트로 사용자에게 표시
   - 비어있는 문장 목록에 대한 안내 메시지 추가

3. **방어적 코드 구현**:
   - try/catch 블록을 사용하여 예외 처리 강화
   - 선택된 문장 수에 대한 정보 표시 추가

### 3.2. API 서비스 개선(api.js)

1. **문장 하이라이트 형식 변환 강화**:
   ```javascript
   // 배열인 경우 (문장 하이라이트)
   if (Array.isArray(value)) {
     // 백엔드가 기대하는 형식으로 변환
     if (indices.length === 0) {
       requestData = { 
         user_answer: "",
         highlight_indices: [],
         answer_type: "sentence_highlight"
       };
     } else if (indices.length === 1) {
       requestData = { 
         user_answer: String(indices[0]),
         highlight_indices: indices,
         answer_type: "sentence_highlight"
       };
     } else {
       requestData = { 
         user_answer: indices.sort((a, b) => a - b).join(','),
         highlight_indices: indices,
         answer_type: "sentence_highlight"
       };
     }
   }
   ```

2. **오류 시 자동 재시도 로직 추가**:
   - 422 오류 발생 시 다른 형식으로 자동 재시도
   - 오류 응답 상세 내용 로깅 개선

3. **예외 처리 강화**:
   - JSON 직렬화 실패 시 안전한 대체 방안 구현
   - 모든 데이터 처리 경로에 예외 처리 추가

### 3.3. Assessment.jsx 개선

1. **하위 문항 처리 로직 개선**:
   ```javascript
   // 배열인 경우는 그대로 저장, 일반 객체만 직렬화
   if (typeof value === 'object' && !Array.isArray(value)) {
     valueToStore = JSON.stringify(value);
   } else {
     valueToStore = value;
   }
   ```

2. **오류 로깅 개선**:
   - API 오류 응답의 상세 내용 로깅
   - 422 유효성 검사 오류에 대한 세부 정보 분석

3. **응답 형식 처리 통일**:
   - 문장 하이라이트 응답을 일관되게 처리
   - API 계층으로 데이터 형식 변환 책임 위임

## 4. 테스트 방법

1. 문장 하이라이트 문항을 포함한 평가 세션 시작
2. 문장 여러 개 선택 및 제거 시도
3. 오류 없이 선택 내용이 저장되는지 확인
4. 하위 문항이 있는 복합 문항에서도 테스트
5. 브라우저 콘솔에서 오류 메시지 확인

## 5. 알려진 제한사항

1. 백엔드 API 형식이 명확하게 문서화되지 않아, 여러 형식을 시도하는 방식으로 구현
2. 매우 복잡한 문장 내용(특수 문자, HTML 등)에서는 추가 테스트 필요
3. 네트워크 연결 문제 시 일시적으로 UI와 서버 상태가 불일치할 수 있음

## 6. 향후 개선 방향

1. 백엔드 API 응답 형식 명확한 문서화
2. 하위 문항과 일반 문항의 데이터 처리 로직 통합
3. UI와 서버 상태 동기화 메커니즘 개선
4. 사용자 피드백 메시지 추가 (저장 성공/실패 알림)

---

*문서 작성: 2025-05-01* 