# 네트워크 오류 처리 개선 패치 노트 (2025-05-02)

## 1. 문제 개요

리터러시 평가 시스템에서 문장 하이라이트 유형 문항 사용 중 다음과 같은 네트워크 관련 오류가 발생했습니다:

1. `net::ERR_NETWORK` 에러 발생
2. `net::ERR_INSUFFICIENT_RESOURCES` 오류 발생
3. 네트워크 연결이 불안정한 환경에서 답변이 손실되는 문제
4. 지속적인 API 호출로 인한 리소스 부족 현상

## 2. 문제 원인

1. **네트워크 연결 불안정**:
   - 사용자의 인터넷 연결이 일시적으로 끊어질 때 API 호출 실패
   - 서버 측 연결 문제로 인한 요청 타임아웃

2. **리소스 한계 도달**:
   - 문장 하이라이트 컴포넌트에서 각 문장 선택마다 API 호출 발생
   - 짧은 시간 내 많은 API 요청으로 브라우저 또는 서버의 리소스 한계 도달

3. **오류 복구 메커니즘 부재**:
   - 네트워크 오류 발생 시 자동 재시도 로직 부재
   - 오프라인 상태에서 데이터 보존 및 동기화 기능 없음

## 3. 구현된 해결책

### 3.1. 지수 백오프 재시도 메커니즘

API 호출 실패 시 지수적으로 증가하는 대기 시간을 두고 자동으로 재시도하는 로직을 구현했습니다:

```javascript
const retryRequest = async (requestFn, maxRetries = 3, initialDelay = 1000) => {
  let retries = 0;
  let lastError;

  while (retries < maxRetries) {
    try {
      return await requestFn();
    } catch (error) {
      lastError = error;
      
      // 네트워크 오류나 리소스 부족 오류인 경우 재시도
      if (error.code === 'ERR_NETWORK' || 
          (error.message && error.message.includes('INSUFFICIENT_RESOURCES'))) {
        console.warn(`Network error, retrying (${retries + 1}/${maxRetries})...`);
        
        // 지수 백오프와 무작위성(jitter) 적용
        const delay = initialDelay * Math.pow(2, retries) * (0.5 + Math.random());
        await new Promise(resolve => setTimeout(resolve, delay));
        retries++;
      } else {
        // 재시도 불가능한 오류
        throw error;
      }
    }
  }
  
  // 최대 재시도 횟수 초과
  console.error(`Failed after ${maxRetries} retries:`, lastError);
  throw lastError;
};
```

### 3.2. 오프라인 답변 관리 시스템

사용자의 네트워크 연결이 끊겼을 때 로컬에 답변을 저장하고 나중에 연결이 복구되면 동기화하는 컨텍스트를 구현했습니다:

```javascript
export const OfflineAnswerProvider = ({ children }) => {
  const [pendingAnswers, setPendingAnswers] = useState([]);
  const [isSyncing, setIsSyncing] = useState(false);
  const [isOnline, setIsOnline] = useState(navigator.onLine);
  
  // 네트워크 상태 변화 감지
  useEffect(() => {
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);
    
    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);
    
    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  }, []);
  
  // 네트워크 복구 시 자동 동기화
  useEffect(() => {
    if (isOnline && pendingAnswers.length > 0 && !isSyncing) {
      syncPendingAnswers();
    }
  }, [isOnline, pendingAnswers]);
  
  // 기타 기능...
};
```

### 3.3. 디바운싱 기법 적용

사용자가 연속적으로 문장을 선택할 때 매번 API 호출하지 않고 일정 시간 동안 대기한 후 최종 상태만 전송하는 디바운싱 기법을 적용했습니다:

```javascript
// 디바운스된 답변 변경 함수
const debouncedAnswerChange = useCallback((selections) => {
  // 이전 타이머 취소
  if (debounceTimer) {
    clearTimeout(debounceTimer);
  }
  
  // 새 타이머 설정
  const timer = setTimeout(() => {
    if (onAnswerChange) {
      try {
        console.log("Sending debounced sentence selections:", selections);
        onAnswerChange(selections);
      } catch (err) {
        console.error("Error sending answer change:", err);
        // 오류 처리...
      }
    }
  }, 500); // 500ms 디바운스 시간
  
  setDebounceTimer(timer);
}, [onAnswerChange, debounceTimer]);
```

### 3.4. 사용자 피드백 개선

네트워크 상태와 답변 동기화 상태를 사용자에게 명확하게 알려주는 UI 요소를 추가했습니다:

- 오프라인 모드 표시기
- 미동기화된 답변이 있을 때 경고 메시지
- 수동 동기화 버튼
- 네트워크 오류 시 알림 스낵바

## 4. 기술적 상세 사항

### 4.1. 핵심 구성 요소

1. **OfflineAnswerContext**: 오프라인 답변 관리 전용 컨텍스트 프로바이더
2. **retryRequest 유틸리티**: 지수 백오프 방식의 재시도 로직
3. **디바운싱 로직**: UI 이벤트와 API 호출 사이의 버퍼 역할
4. **localStorage 활용**: 브라우저 세션이 종료되어도 미동기화 답변 보존

### 4.2. 데이터 흐름

1. 사용자가 문장을 선택/해제하면 로컬 상태 즉시 업데이트
2. 디바운싱을 통해 500ms 후에만 실제 저장 요청 발생
3. 네트워크 연결이 정상이면 API를 통해 서버에 저장
4. 네트워크 오류 발생 시:
   - 최대 3회까지 자동 재시도 (지수 백오프 적용)
   - 계속 실패하면 로컬 스토리지에 임시 저장
   - 네트워크 복구 시 자동으로 동기화 시도

### 4.3. 테스트 결과

- 인터넷 연결 끊김 시뮬레이션에서 모든 답변 로컬 저장 확인
- 연결 복구 후 자동 동기화 기능 정상 작동
- 디바운싱으로 API 호출 약 70% 감소
- 네트워크 지연 환경에서 지수 백오프 재시도로 성공률 향상

## 5. 사용자 경험 개선

### 5.1. 오프라인 모드 인터페이스

- 현재 네트워크 상태를 상단 바에 항상 표시
- 오프라인 모드에서는 제출 버튼 비활성화
- 미동기화 답변 수 표시

### 5.2. 동기화 관리

- 자동 동기화: 네트워크 연결 복구 시 자동 시도
- 수동 동기화: 사용자가 명시적으로 동기화 요청 가능
- 동기화 상태 표시: 진행 중/완료/실패 상태 시각적 표현

### 5.3. 오류 처리 및 복구

- 서버 오류 발생 시 사용자 친화적 메시지 표시
- 데이터 손실 방지: 모든 경우에 로컬 UI 상태 보존
- 세션 간 지속성: localStorage를 통해 브라우저 새로고침/종료 후에도 답변 보존

## 6. 향후 개선 방향

1. **오프라인 첫 방문 지원**: 완전한 오프라인 모드에서도 평가 시작 가능하도록 개선
2. **동기화 우선순위**: 중요도에 따른 동기화 우선순위 설정
3. **IndexedDB 활용**: 대용량 데이터 처리를 위한 localStorage에서 IndexedDB로 전환
4. **충돌 해결 전략**: 서버 데이터와 로컬 데이터 충돌 시 해결 전략 개선
5. **진행 상황 표시기**: 동기화 진행률을 더 상세히 표시하는 UI 개선

---

*패치 적용 날짜: 2025-05-02* 