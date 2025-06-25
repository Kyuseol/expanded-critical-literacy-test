
# 온라인 리터러시 평가 시스템 패치노트 (2025-04-30)

## 1. 주요 수정 사항

### 문항 관리 기능 버그 수정
- 문항 수정 시 발생하던 `'dict' object has no attribute 'dict'` 오류 해결
- 서버 데이터 처리 로직 개선으로 중첩 객체 처리 안정성 향상
- 문항 생성 로직도 같은 방식으로 개선하여 일관성 유지

### CORS 정책 문제 해결
- 프론트엔드의 포트 3001에서 백엔드(8000)로의 API 요청 실패 문제 해결
- API 통신 시 인증 정보 포함 설정 개선

## 2. 기술적 상세 내용

### 2.1 중첩 객체 처리 로직 개선

백엔드에서 문항 데이터 처리 시 중첩된 객체(sub_questions, sources 등)를 적절히 처리하지 못하는 문제가 있었습니다. 이를 해결하기 위해 재귀적으로 모든 계층의 중첩 객체를 처리할 수 있는 로직을 구현했습니다.

```python
# 재귀적으로 모든 중첩 객체의 dict() 메서드 호출
def process_nested_objects(data):
    if isinstance(data, dict):
        return {k: process_nested_objects(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [process_nested_objects(item) for item in data]
    else:
        return safe_dict_call(data)

# dict() 메서드를 안전하게 호출
def safe_dict_call(obj):
    if hasattr(obj, 'dict'):
        try:
            return obj.dict()
        except Exception as e:
            print(f"Error calling dict() method: {e}")
            return obj
    return obj
```

이 개선된 로직은 다음과 같은 장점이 있습니다:
- 모든 깊이의 중첩 객체를 안전하게 처리
- 예외 처리 강화로 시스템 안정성 향상
- 디버깅을 위한 상세 로그 출력

### 2.2 CORS 정책 설정 개선

#### 2.2.1 백엔드 CORS 설정

FastAPI의 CORS 미들웨어 설정을 업데이트하여 포트 3001에서의 요청도 허용하도록 변경했습니다.

```python
# CORS 설정
origins = [
    "http://localhost:3000",  # React 개발 서버 기본 포트
    "http://localhost:3001",  # 추가 React 개발 서버 포트
    # 필요한 경우 여기에 실제 배포된 프론트엔드의 URL을 추가합니다.
    # 예: "https://your-frontend-domain.com"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # 모든 메소드 허용 (GET, POST, PUT, DELETE, PATCH, OPTIONS 등)
    allow_headers=["*"],  # 모든 헤더 허용
    expose_headers=["*"],  # 모든 헤더 노출
    max_age=3600,  # 1시간 동안 프리플라이트 요청 결과 캐싱
)
```

#### 2.2.2 프론트엔드 API 호출 개선

프론트엔드에서 fetch API를 사용한 요청 시 적절한 CORS 옵션을 설정했습니다.

```javascript
// 테스트용 로그인 함수 (axios 대신 fetch 사용)
testLogin: async (studentId, name) => {
  console.log("Test login attempt using fetch API");
  try {
    // CORS 디버깅 엔드포인트 먼저 호출
    const debugResponse = await fetch('http://localhost:8000/debug-cors', {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      },
      credentials: 'include',  // 쿠키 포함
      mode: 'cors'  // CORS 모드 명시
    });
    
    // 실제 로그인 요청
    const response = await fetch('http://localhost:8000/api/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Accept': 'application/json',
      },
      credentials: 'include',  // 쿠키 포함
      mode: 'cors',  // CORS 모드 명시
      body: `username=${studentId}&password=${name}`,
    });
    
    // 응답 처리...
  } catch (error) {
    // 에러 처리...
  }
}
```

## 3. CORS 정책 유지 가이드라인

### 3.1 개발 환경에서의 CORS 관리

1. **백엔드 설정**:
   - 개발 중인 모든 프론트엔드 포트를 `origins` 배열에 포함
   - 개발 단계에서는 `allow_credentials=True` 설정 유지
   - CORS 디버깅 엔드포인트(`/debug-cors`)를 활용해 요청 헤더와 서버 설정 확인

2. **프론트엔드 설정**:
   - API 요청 시 일관된 설정 사용:
     - `credentials: 'include'` - 인증 정보(쿠키) 포함
     - `mode: 'cors'` - 명시적 CORS 모드 설정
     - 적절한 'Content-Type' 및 'Accept' 헤더 설정

3. **문제 해결**:
   - 브라우저 콘솔에서 CORS 오류 확인
   - 백엔드 로그에서 요청 헤더 및 응답 로그 확인
   - OPTIONS 요청(프리플라이트) 처리 확인

### 3.2 배포 환경에서의 CORS 관리

1. **보안 강화**:
   - 운영 환경에서는 허용할 도메인을 명확히 제한
   ```python
   origins = [
       "https://your-production-domain.com",
       "https://your-staging-domain.com"
   ]
   ```
   
2. **취약점 방지**:
   - `allow_origins='*'` 설정은 사용하지 않음
   - 필요한 HTTP 메소드만 명확히 허용
   ```python
   allow_methods=["GET", "POST", "PUT", "DELETE"]
   ```
   
3. **모니터링**:
   - CORS 관련 오류 로깅 및 모니터링 설정
   - 비정상적인 CORS 요청 패턴 감지 시스템 구축 권장

## 4. 향후 개선 사항

- API 응답 시간 최적화
- 에러 핸들링 및 사용자 피드백 개선
- CORS 설정을 환경 변수로 분리하여 관리 용이성 향상
- 프론트엔드 빌드 최적화 및 불필요한 import 정리

## 5. 결론

이번 패치를 통해 문항 관리 기능의 안정성과 CORS 정책 관련 문제를 해결했습니다. 특히 CORS 설정은 개발/운영 환경에서 웹 애플리케이션의 안정적인 동작을 위해 핵심적인 요소이므로, 지속적인 관리와 모니터링이 필요합니다.

---

*문서 작성: 2025-04-30*
