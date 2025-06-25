import axios from 'axios';

// Docker 환경에서는 환경변수로 백엔드 URL을 설정
// 백엔드 URL 직접 지정 (CORS 문제 해결을 위해)
const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// 브라우저 콘솔에 로그
console.log('API URL 설정:', process.env.REACT_APP_API_URL ? 
             process.env.REACT_APP_API_URL : '프록시 사용 (CORS 방지를 위한 상대 경로)');

// Backend health check
const checkBackendHealth = async () => {
  try {
    console.log('Backend health check initiated');
    // 올바른 백엔드 URL로 health check 요청
    const backendUrl = API_URL || 'http://localhost:8000';
    const response = await axios.get(`${backendUrl}/api/health`, { 
      timeout: 5000,
      // Bypass any error interceptors
      validateStatus: () => true 
    });
    
    // Check if we got a successful response from the proxy endpoint
    if (response.status === 200) {
      console.log('Backend health check succeeded:', response.data);
      return {
        isConnected: true,
        message: response.data?.message || '백엔드 서버 연결됨'
      };
    } else {
      console.warn('Backend health check returned status:', response.status);
      // 프록시 모드 실패 시 백엔드에 직접 핑 요청
      try {
        const backendUrl = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000';
        const directResponse = await axios.get(`${backendUrl}/ping`, {
          timeout: 3000,
          validateStatus: () => true,
          withCredentials: false  // CORS 문제 방지
        });
        if (directResponse.status === 200) {
          console.log('Direct backend health check succeeded');
          return { isConnected: true, message: '백엔드 서버 직접 연결 성공' };
        }
      } catch (directErr) {
        console.log('Direct backend health check failed:', directErr.message);
      }

      return {
        isConnected: false,
        message: response.data?.message || '백엔드 서버 연결 실패',
        help: response.data?.help
      };
    }
  } catch (error) {
    console.error('백엔드 서버 연결 확인 중 오류:', error.message);
    
    // Add a direct fallback check if the proxy health check fails
    try {
      // Try a direct connection using API_URL environment variable
      console.log('직접 백엔드 연결 확인 중...');
      const backendUrl = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000';
      const directResponse = await axios.get(`${backendUrl}/ping`, { 
        timeout: 3000,
        validateStatus: () => true
      });
      
      console.log('Direct backend check result:', directResponse.status);
      if (directResponse.status < 500) {
        return {
          isConnected: true,
          message: '백엔드 서버에 직접 연결됨 (프록시 우회)'
        };
      }
    } catch (directError) {
      console.warn('Direct backend check also failed:', directError.message);
    }
    
    // Check if we got a structured error response from the proxy
    if (error.response && error.response.data) {
      return {
        isConnected: false,
        message: error.response.data.message || '백엔드 서버 연결 실패',
        help: error.response.data.help
      };
    }
    
    return {
      isConnected: false,
      message: '백엔드 서버 연결 확인 불가: ' + error.message,
      help: '백엔드 서버를 실행하려면: cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000'
    };
  }
};

// axios 인스턴스 생성
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
    'Accept': 'application/json'
  },
  // withCredentials: true,  // CORS 요청에 쿠키와 HTTP 인증 포함
  // 타임아웃 설정
  timeout: 15000 // 15초 타임아웃 설정
});

// 요청 인터셉터 - 토큰 추가
api.interceptors.request.use(
  async (config) => {
    console.log('API 요청 시작:', config.method.toUpperCase(), config.url);
    
    // Skip health checks for health-related endpoints to prevent loops
    if (config.url === '/api/health' || (API_URL && config.url === `${API_URL}/api/`)) {
      return config;
    }
    
    // Get token before health check to reduce unnecessary operations
    const token = localStorage.getItem('token');
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`;
    }
    
    // Only perform health check for critical endpoints and not too frequently
    // Use a timestamp-based approach to avoid too many checks
    const now = Date.now();
    const lastHealthCheck = localStorage.getItem('last_health_check');
    const healthCheckInterval = 10000; // 10 seconds minimum between checks
    
    if (
      ['/api/login', '/api/admin/questions'].includes(config.url) && 
      (!lastHealthCheck || now - parseInt(lastHealthCheck) > healthCheckInterval)
    ) {
      try {
        localStorage.setItem('last_health_check', now);
        const health = await checkBackendHealth();
        if (!health.isConnected) {
          console.warn('Backend appears offline, but proceeding with request anyway');
        }
      } catch (error) {
        console.warn('Backend health check failed, continuing with request:', error);
        // Continue with the request, but it might fail
      }
    }
    
    return config;
  },
  (error) => {
    console.error('API 요청 인터셉터 오류:', error);
    return Promise.reject(error);
  }
);

// 응답 인터셉터 - 에러 처리
api.interceptors.response.use(
  (response) => {
    console.log('API 응답 성공:', response.config.method.toUpperCase(), response.config.url);
    return response;
  },
  (error) => {
    console.error('API 응답 오류:', error);
    
    // 오류 상세 정보 로깅
    if (error.response) {
      console.error('응답 데이터:', error.response.data);
      // 상세 구조 로깅 추가
      if (typeof error.response.data === 'object') {
        console.error('응답 데이터 상세 구조:', JSON.stringify(error.response.data, null, 2));
        
        // 유효성 검사 오류 메시지 확인 (FastAPI 형식)
        if (error.response.data.detail) {
          console.error('상세 오류 메시지:', 
            typeof error.response.data.detail === 'object' 
              ? JSON.stringify(error.response.data.detail, null, 2)
              : error.response.data.detail
          );
        }
      }
      console.error('응답 상태:', error.response.status);
      console.error('응답 헤더:', error.response.headers);
      
      // 401 에러 시 로그인 페이지로 리다이렉트
      if (error.response.status === 401) {
        console.warn('인증 만료, 로그인 페이지로 이동합니다.');
        localStorage.removeItem('token');
        window.location.href = '/login';
      }
    } else if (error.request) {
      console.error('응답을 받지 못했습니다:', error.request);
    } else {
      console.error('요청 설정 중 오류 발생:', error.message);
    }
    
    return Promise.reject(error);
  }
);

// Add this utility function for retry with exponential backoff
const retryRequest = async (requestFn, maxRetries = 3, initialDelay = 1000) => {
  let retries = 0;
  let lastError;

  while (retries < maxRetries) {
    try {
      return await requestFn();
    } catch (error) {
      lastError = error;
      
      // Check if it's a network error or resource limitation
      if (error.code === 'ERR_NETWORK' || 
          (error.message && error.message.includes('INSUFFICIENT_RESOURCES'))) {
        console.warn(`Network error, retrying (${retries + 1}/${maxRetries})...`);
        
        // Exponential backoff with jitter
        const delay = initialDelay * Math.pow(2, retries) * (0.5 + Math.random());
        await new Promise(resolve => setTimeout(resolve, delay));
        retries++;
      } else {
        // Not a retryable error
        throw error;
      }
    }
  }
  
  // If we've used all retries
  console.error(`Failed after ${maxRetries} retries:`, lastError);
  throw lastError;
};

// 인증 관련 API
const authAPI = {
  login: async (studentId, name) => {
    console.log(`🚀 프록시를 통한 로그인 시도: ${studentId} / ${name}`);
    try {
      const params = new URLSearchParams();
      params.append('username', studentId);
      params.append('password', name);
      
      // api 인스턴스 사용 (프록시)
      console.log(`📡 로그인 요청: /api/login`);
      
      // 프록시를 통한 요청: withCredentials 제거하고 상대 경로 사용
      const response = await api.post('/api/login', params, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'Accept': 'application/json'
        }
        // withCredentials:true 제거 - CORS 문제 발생
      });
      
      console.log("✅ 로그인 성공:", response.data);
      
      // 토큰 저장 및 디코딩
      if (response.data.access_token) {
        localStorage.setItem('token', response.data.access_token);
        console.log("💾 토큰이 저장되었습니다");
        
        // JWT 토큰 디코딩 (디버깅용)
        try {
          const tokenParts = response.data.access_token.split('.');
          console.log('🔍 JWT 토큰 파트 수:', tokenParts.length);
          if (tokenParts.length === 3) {
            // Base64 디코딩 시 패딩 문제 해결
            const base64Payload = tokenParts[1];
            const paddedPayload = base64Payload + '='.repeat((4 - base64Payload.length % 4) % 4);
            const decodedPayload = atob(paddedPayload);
            const payload = JSON.parse(decodedPayload);
            console.log("🔍 JWT 토큰 페이로드:", payload);
            console.log("🔐 토큰 내 is_admin 값:", payload.is_admin);
            console.log("🔐 토큰 내 sub 값:", payload.sub);
            console.log("🔐 토큰 내 exp 값:", payload.exp);
          }
        } catch (tokenError) {
          console.warn("⚠️ JWT 토큰 디코딩 실패:", tokenError);
          console.log("🔍 토큰 원본:", response.data.access_token);
        }
      } else {
        console.warn("⚠️ 토큰이 응답에 포함되지 않았습니다");
      }
      
      return response;
    } catch (error) {
      console.error("❌ 로그인 오류:", error.message);
      
      // 오류 세부 정보 로깅
      if (error.response) {
        console.error("서버 응답:", error.response.status, error.response.data);
      } else if (error.request) {
        console.error("응답 없음:", error.request);
        console.error("백엔드 서버가 실행 중인지 확인하세요 (8000 포트)");
      }
      
      throw error;
    }
  },
  
  // 테스트용 로그인 함수 (axios 사용)
  testLogin: async (studentId, name) => {
    console.log("Test login attempt using axios");
    try {
      // CORS 디버깅 엔드포인트 호출
      const backendUrl = process.env.REACT_APP_API_URL || 'http://127.0.0.1:8000';
      const debugResponse = await fetch(`${backendUrl}/debug-cors`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
        credentials: 'include',
        mode: 'cors'
      });
      
      // 실제 로그인 요청
      const response = await fetch(`${backendUrl}/api/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'Accept': 'application/json',
        },
        credentials: 'include',
        mode: 'cors',
        body: `username=${studentId}&password=${name}`,
      });
      
      console.log("Login successful with axios:", response.data);
      
      // 토큰 저장
      if (response.data.access_token) {
        localStorage.setItem('token', response.data.access_token);
      }
      
      return { data: response.data };
    } catch (error) {
      console.error("Test login error:", error);
      if (error.response) {
        console.error("Error response:", error.response.status, error.response.data);
        return { data: { error: true, message: error.response.data } };
      } else if (error.request) {
        console.error("No response received:", error.request);
        return { data: { error: true, message: "서버에서 응답이 없습니다" } };
      } else {
        console.error("Request error:", error.message);
        return { data: { error: true, message: error.message } };
      }
    }
  },
  
  getProfile: async () => {
    try {
      // api 인스턴스 사용 (프록시)
      console.log(`👤 프로필 요청: /api/me`);
      
      const token = localStorage.getItem('token');
      if (!token) {
        console.error('❌ 프로필 요청 실패: 토큰이 없습니다');
        throw new Error('인증 토큰이 없습니다');
      }
      
      console.log('🎫 저장된 토큰:', token.substring(0, 50) + '...');
      
      const response = await api.get('/api/me', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      console.log("✅ 프로필 로드 성공:", response.data);
      console.log("🔍 프로필 상세 정보:", {
        student_id: response.data.student_id,
        name: response.data.name,
        is_admin: response.data.is_admin,
        id: response.data.id
      });
      
      if (response.data.is_admin) {
        console.log("🔑 관리자 권한 확인됨!");
      } else {
        console.log("👨‍🎓 일반 사용자로 확인됨");
      }
      
      return response;
    } catch (error) {
      console.error("❌ 프로필 로드 오류:", error.message);
      
      // 오류 세부 정보 로깅
      if (error.response) {
        console.error("서버 응답:", error.response.status, error.response.data);
      } else if (error.request) {
        console.error("응답 없음:", error.request);
        console.error("백엔드 서버가 실행 중인지 확인하세요 (8000 포트)");
      }
      
      throw error;
    }
  },
};

// 평가 관련 API
const assessmentAPI = {
  getQuestions: async () => {
    try {
      console.log("First trying assessment questions endpoint...");
      // First try the assessment endpoint
      const response = await api.get('/api/assessment/questions');
      console.log("Assessment endpoint response:", response.data);
      
      // Check if the data is valid and log detail about sub_questions and sources
      if (response && response.data && Array.isArray(response.data) && response.data.length > 0) {
        console.log("Found", response.data.length, "questions");
        response.data.forEach((q, index) => {
          console.log(`Question ${index + 1} (ID: ${q.id}):`);
          console.log("- prompt/stem:", q.prompt || q.stem);
          console.log("- ai_response:", q.ai_response ? "Present" : "Missing");
          console.log("- sources:", Array.isArray(q.sources) ? `${q.sources.length} sources` : "Missing");
          console.log("- sub_questions:", Array.isArray(q.sub_questions) ? `${q.sub_questions.length} sub-questions` : "Missing");
        });
        return response;
      } else {
        throw new Error("Assessment endpoint returned no questions");
      }
    } catch (error) {
      console.warn("Assessment questions endpoint failed, trying admin endpoint as fallback:", error);
      try {
        // If that fails, try the admin endpoint as fallback
        console.log("Trying admin questions endpoint as fallback...");
        const response = await api.get('/api/admin/questions');
        console.log("Admin endpoint response:", response.data);
        
        // Log details about admin questions
        if (response && response.data && Array.isArray(response.data) && response.data.length > 0) {
          console.log("Found", response.data.length, "admin questions");
          response.data.forEach((q, index) => {
            console.log(`Admin Question ${index + 1} (ID: ${q.id}):`);
            console.log("- prompt/stem:", q.prompt || q.stem);
            console.log("- ai_response:", q.ai_response ? "Present" : "Missing");
            console.log("- sources:", Array.isArray(q.sources) ? `${q.sources.length} sources` : "Missing");
            console.log("- sub_questions:", Array.isArray(q.sub_questions) ? `${q.sub_questions.length} sub-questions` : "Missing");
          });
        }
        return response;
      } catch (fallbackError) {
        console.error("Both endpoints failed:", fallbackError);
        throw fallbackError;
      }
    }
  },
  startAssessment: (userId) => api.post('/api/assessment/start', { user_id: userId }),
  saveAnswer: (questionId, answerData) => {
    console.log("답변 저장 요청:", questionId, answerData);
    
    // 백엔드 API 요구 사항에 맞게 데이터 구조화
    let requestData;
    
    // answerData 형식 로깅
    console.log("답변 데이터 타입:", typeof answerData);
    console.log("답변 데이터 상세:", 
      typeof answerData === 'object' ? JSON.stringify(answerData) : answerData
    );

    // 하위 문항 처리 확인
    const isSubQuestion = answerData && typeof answerData === 'object' && 'sub_question_index' in answerData;
    const isHighlightType = (
      (Array.isArray(answerData)) || 
      (answerData && answerData.answer_type === 'sentence_highlight') ||
      (answerData && answerData.highlight_indices)
    );
    
    console.log("하위 문항 여부:", isSubQuestion);
    console.log("하이라이트 유형 여부:", isHighlightType);
    
    // 데이터 형식에 따른 처리
    if (isSubQuestion) {
      // 하위 문항 케이스
      requestData = { ...answerData };
      
      // 하위 문항 중 하이라이트 유형 특별 처리
      if (isHighlightType || (answerData.highlight_indices && Array.isArray(answerData.highlight_indices))) {
        const highlightIndices = answerData.highlight_indices || [];
        
        // 백엔드가 예상하는 형식으로 변환
        if (!('user_answer' in answerData) || answerData.user_answer === undefined) {
          // user_answer가 없는 경우 직접 생성
          if (highlightIndices.length === 0) {
            // 선택 없음
            requestData.user_answer = "";
          } else if (highlightIndices.length === 1) {
            // 하나만 선택 - 단일 인덱스로 전송
            requestData.user_answer = String(highlightIndices[0]);
          } else {
            // 여러 개 선택 - 쉼표로 구분된 문자열
            requestData.user_answer = highlightIndices.sort((a, b) => a - b).join(',');
          }
        }
        
        // 데이터 형식 확인
        requestData.sub_question_index = answerData.sub_question_index;
        // 원본 배열도 함께 보내 백엔드 호환성 확보
        requestData.highlight_indices = highlightIndices;
        // 요청 타입 지정
        requestData.answer_type = "sentence_highlight";
      }
    } else if (Array.isArray(answerData)) {
      // 배열 형식 (문장 하이라이트 문항에서 전달되는 선택된 문장 인덱스 배열)
      const indices = answerData;
      
      // 백엔드가 가장 가능성 높게 기대하는 형식으로 변환
      if (indices.length === 0) {
        // 선택 없음
        requestData = { 
          user_answer: "",
          highlight_indices: [],
          answer_type: "sentence_highlight"
        };
      } else if (indices.length === 1) {
        // 하나만 선택 - 단일 값
        requestData = { 
          user_answer: String(indices[0]),
          highlight_indices: indices,
          answer_type: "sentence_highlight"
        };
      } else {
        // 여러 개 선택 - 쉼표로 구분된 문자열
        requestData = { 
          user_answer: indices.sort((a, b) => a - b).join(','),
          highlight_indices: indices,
          answer_type: "sentence_highlight"
        };
      }
      
      // 로그에 최종 요청 형태 확인
      console.log("문장 하이라이트 최종 요청 형태:", requestData);
    } else if (typeof answerData === 'object' && answerData.answer_type === 'sentence_highlight') {
      // 이미 구조화된 문장 하이라이트 데이터
      requestData = answerData;
      
      // highlight_indices가 있고 user_answer가 없는 경우 채워넣기
      if (Array.isArray(answerData.highlight_indices) && (!answerData.user_answer || answerData.user_answer === undefined)) {
        const indices = answerData.highlight_indices;
        if (indices.length === 0) {
          requestData.user_answer = "";
        } else if (indices.length === 1) {
          requestData.user_answer = String(indices[0]);
        } else {
          requestData.user_answer = indices.sort((a, b) => a - b).join(',');
        }
      }
      
      console.log("구조화된 문장 하이라이트 최종 요청:", requestData);
    } else if (typeof answerData === 'string') {
      // 문자열 형식 (기존 로직)
      requestData = { user_answer: answerData };
    } else if (answerData && typeof answerData === 'object') {
      // user_answer 필드가 있는 경우
      if ('user_answer' in answerData) {
        // 기존 구조 유지
        requestData = answerData;
      } else {
        // 그 외 객체 (JSON으로 직렬화하여 전송)
        try {
          requestData = { user_answer: JSON.stringify(answerData) };
        } catch (err) {
          console.error("객체 직렬화 오류:", err);
          requestData = { user_answer: String(answerData) || '' };
        }
      }
    } else {
      // 기타 케이스 (기본값)
      requestData = { user_answer: String(answerData || '') };
    }
    
    console.log("최종 요청 데이터:", requestData);
    
    // 요청 실패 시 재시도 로직 - 지수 백오프 적용
    return retryRequest(
      () => api.patch(`/api/assessment/answer/${questionId}`, requestData),
      3,  // 최대 3회 재시도
      1000 // 초기 지연 시간 1초
    ).catch(error => {
      console.error("답변 저장 실패, 오류 세부 정보:", error);
      
      // 네트워크 오류 또는 리소스 부족 오류 처리
      if (error.code === 'ERR_NETWORK' || 
          (error.message && error.message.includes('INSUFFICIENT_RESOURCES'))) {
        console.warn("네트워크 또는 리소스 오류로 인해 로컬 상태만 업데이트합니다.");
        // 이 경우 UI는 이미 업데이트되어 있으므로 사용자 경험 유지
        // 로컬 저장 시도: 추후 동기화에 사용할 수 있음
        try {
          const pendingUpdates = JSON.parse(localStorage.getItem('pendingAnswerUpdates') || '[]');
          pendingUpdates.push({
            questionId,
            requestData,
            timestamp: new Date().getTime()
          });
          localStorage.setItem('pendingAnswerUpdates', JSON.stringify(pendingUpdates));
          console.log("답변이 로컬에 저장되었습니다. 네트워크 연결 시 동기화 예정");
        } catch (e) {
          console.error("로컬 저장 실패:", e);
        }
        
        // 오류는 발생했지만 UI는 업데이트되었으므로 진행 허용
        return { localOnly: true, data: { success: true, local_only: true } };
      }
      
      // 422 유효성 검사 오류 처리 (기존 코드)
      if (error.response && error.response.status === 422 && isHighlightType) {
        console.log("422 오류로 인해 대체 형식으로 재시도합니다.");
        
        // 다양한 백엔드 호환 형식 시도
        let fallbackData;
        
        if (isSubQuestion) {
          // 하위 문항인 경우
          const indices = Array.isArray(answerData.highlight_indices) ? answerData.highlight_indices : [];
          
          // 첫번째 시도: JSON 문자열
          fallbackData = {
            sub_question_index: answerData.sub_question_index,
            user_answer: JSON.stringify(indices),
            answer_type: "sentence_highlight"
          };
        } else {
          // 일반 문항인 경우
          const indices = Array.isArray(answerData) ? 
                         answerData : 
                         (answerData.highlight_indices || []);
          
          // 첫번째 시도: JSON 문자열
          fallbackData = {
            user_answer: JSON.stringify(indices),
            answer_type: "sentence_highlight"
          };
        }
        
        console.log("대체 요청 데이터 (1차):", fallbackData);
        
        // 첫번째 재시도
        return retryRequest(
          () => api.patch(`/api/assessment/answer/${questionId}`, fallbackData),
          1, // 한 번만 시도
          300 // 더 짧은 대기 시간
        ).catch(firstError => {
          console.log("1차 대체 형식 실패, 2차 시도:", firstError);
          
          // 두번째 시도: 쉼표로 구분된 문자열
          if (isSubQuestion) {
            const indices = Array.isArray(answerData.highlight_indices) ? answerData.highlight_indices : [];
            fallbackData = {
              sub_question_index: answerData.sub_question_index,
              user_answer: indices.join(','),
              highlight_indices: null // 명시적으로 배열 제거
            };
          } else {
            const indices = Array.isArray(answerData) ? 
                           answerData : 
                           (answerData.highlight_indices || []);
            fallbackData = {
              user_answer: indices.join(','),
              highlight_indices: null // 명시적으로 배열 제거
            };
          }
          
          console.log("대체 요청 데이터 (2차):", fallbackData);
          
          // 두번째 재시도
          return retryRequest(
            () => api.patch(`/api/assessment/answer/${questionId}`, fallbackData),
            1, // 한 번만 시도
            300 // 더 짧은 대기 시간
          ).catch(secondError => {
            console.log("2차 대체 형식도 실패, 일반 형식으로 최종 시도:", secondError);
            
            // 세번째(최종) 시도: 단순 문자열
            if (isSubQuestion) {
              fallbackData = {
                sub_question_index: answerData.sub_question_index,
                user_answer: "" // 빈 답변이라도 저장
              };
            } else {
              fallbackData = {
                user_answer: "" // 빈 답변이라도 저장
              };
            }
            
            console.log("대체 요청 데이터 (최종):", fallbackData);
            
            // 세번째(최종) 재시도
            return api.patch(`/api/assessment/answer/${questionId}`, fallbackData)
              .catch(finalError => {
                console.error("모든 대체 형식 실패:", finalError);
                // UI는 이미 업데이트되어 있으므로 조용히 실패
                return { localOnly: true, data: { success: true, local_only: true, error: true } };
              });
          });
        });
      }
      
      throw error;
    });
  },
  submitAssessment: () => api.post('/api/assessment/submit'),
};

// 관리자 관련 API
const adminAPI = {
  // 모든 문항 가져오기
  fetchQuestions: async () => {
    console.log("Fetching admin questions...");
    try {
      // First check backend health
      const health = await checkBackendHealth();
      if (!health.isConnected) {
        console.error("Backend health check failed before fetching questions:", health.message);
        throw new Error(`문항 로드 실패: ${health.message}`);
      }
      
      // Add retry mechanism
      const response = await retryRequest(
        () => api.get('/api/admin/questions'),
        2, // max retries
        1000 // initial delay in ms
      );
      
      console.log("Admin questions fetched:", response.data);
      return response.data; // Return the data array directly
    } catch (error) {
      console.error("Error fetching admin questions:", error);
      
      // Provide more helpful error messages
      console.log("Response status:", error.response?.status);
      console.log("Response data:", error.response?.data);
      
      // More specific error handling
      if (error.isBackendOffline) {
        throw new Error(`문항 로드 실패: 백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.`);
      } else if (error.response?.data?.detail) {
        throw new Error(`문항 로드 실패: ${error.response.data.detail}`);
      } else if (error.message) {
        throw new Error(`문항 로드 실패: ${error.message}`);
      } else {
        throw new Error("문항 로드 실패: 알 수 없는 오류가 발생했습니다.");
      }
    }
  },
  createQuestion: async (questionData) => {
    console.log("Creating new question with data:", JSON.stringify(questionData, null, 2));
    
    // 인증 토큰 확인
    const token = localStorage.getItem('token');
    if (!token) {
      console.error("No authentication token found");
      return Promise.reject(new Error("인증이 필요합니다. 로그인 해주세요."));
    }
    
    // 문항 유형 확인
    const questionType = questionData.question_type || 'mcq';
    console.log(`문항 유형: ${questionType}`);
    
    // 문항 유형별 필수 필드 검증
    let validationErrors = [];
    
    if (!questionData.title || !questionData.title.trim()) {
      validationErrors.push("문항 제목이 필요합니다");
    }
    
    if (!questionData.stem && !questionData.prompt) {
      validationErrors.push("문항 지문이 필요합니다");
    }
    
    // 드래그 앤 드롭 유형 검증
    if (questionType === 'drag_drop') {
      if (!questionData.drag_items || !Array.isArray(questionData.drag_items) || questionData.drag_items.length === 0) {
        validationErrors.push("드래그 아이템이 필요합니다");
      }
      
      if (!questionData.drop_targets || !Array.isArray(questionData.drop_targets) || questionData.drop_targets.length === 0) {
        validationErrors.push("드롭 타겟이 필요합니다");
      }
    }
    
    // OX 체크 유형 검증
    if (questionType === 'ox_check') {
      if (!questionData.ox_statements || !Array.isArray(questionData.ox_statements) || questionData.ox_statements.length === 0) {
        validationErrors.push("OX 진술문이 필요합니다");
      }
    }
    
    // 문장 하이라이트 유형 검증
    if (questionType === 'sentence_highlight') {
      if (!questionData.text_block && !questionData.text_sentences) {
        validationErrors.push("문장 하이라이트 텍스트가 필요합니다");
      }
    }
    
    // 검증 오류가 있으면 거부
    if (validationErrors.length > 0) {
      console.error("문항 데이터 검증 오류:", validationErrors);
      return Promise.reject({
        message: "문항 데이터 검증 오류",
        errors: validationErrors
      });
    }

    // First, check backend connectivity before attempting to save
    try {
      const healthCheck = await checkBackendHealth();
      if (!healthCheck.isConnected) {
        console.error("Backend is not connected. Cannot save question:", healthCheck.message);
        return Promise.reject({
          message: `백엔드 서버 연결 실패: ${healthCheck.message}`,
          errors: ["백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요."]
        });
      }
    } catch (error) {
      console.error("Health check failed:", error);
      // Continue anyway - we'll let the API request itself fail if needed
    }
    
    // 향상된 재시도 로직으로 API 요청
    const maxRetries = 3;
    let retryCount = 0;
    let lastError = null;
    let savedQuestion = null;

    while (retryCount < maxRetries) {
      try {
        console.log(`문항 생성 시도 #${retryCount + 1}`);
        
        // Try different request methods
        let requestMethod = retryCount === 0 ? 'regular' : 
                           retryCount === 1 ? 'no-websocket' : 'direct';
        
        console.log(`Using request method: ${requestMethod}`);
        
        let response;
        
        if (requestMethod === 'regular') {
          // Regular request through proxy
          response = await api.post('/api/admin/questions', questionData, {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json'
            },
            timeout: 10000
          });
        } 
        else if (requestMethod === 'no-websocket') {
          // Disable WebSocket
          response = await api.post('/api/admin/questions', questionData, {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json',
              'X-Disable-WebSocket': 'true' // Signal to proxy to disable WebSocket
            },
            timeout: 10000
          });
        }
        else if (requestMethod === 'direct') {
          // Direct request to backend (bypassing proxy)
          response = await axios.post('http://127.0.0.1:8000/api/admin/questions', questionData, {
            headers: {
              'Authorization': `Bearer ${token}`,
              'Content-Type': 'application/json'
            },
            timeout: 10000
          });
        }
        
        console.log("Question created successfully:", response.data);
        
        // Store the saved question for verification
        savedQuestion = response.data;
        
        // Verify the question was actually saved by requesting it back
        try {
          console.log(`Verifying question ID ${savedQuestion.id} was saved...`);
          
          // Wait a moment to ensure database commit is complete
          await new Promise(resolve => setTimeout(resolve, 1000));
          
          // Attempt to fetch the question directly from backend to confirm it exists
          const verifyResponse = await api.get(`/api/admin/questions/${savedQuestion.id}`, {
            headers: {
              'Authorization': `Bearer ${token}`,
              'X-Disable-WebSocket': 'true' // Use HTTP for verification
            },
            timeout: 5000
          }).catch(async err => {
            console.log("Individual question fetch failed, trying full question list...");
            
            // If individual endpoint failed, try to get all questions
            const allQuestionsResponse = await api.get('/api/admin/questions', {
              headers: {
                'Authorization': `Bearer ${token}`,
                'X-Disable-WebSocket': 'true'
              },
              timeout: 5000
            });
            
            // Check if our question is in the list
            const foundQuestion = allQuestionsResponse.data.find(q => q.id === savedQuestion.id);
            if (foundQuestion) {
              console.log("Question verified in full list!");
              return { data: foundQuestion };
            }
            throw new Error("Question not found in database");
          });
          
          console.log("Verification successful:", verifyResponse.data);
          // Successfully saved and verified
          return savedQuestion;
        } catch (verifyError) {
          console.error("Verification failed:", verifyError);
          
          // Store the verification error
          lastError = {
            message: "Verification failed: The question may have been saved, but couldn't be confirmed in the database",
            originalError: verifyError,
            possiblySuccessful: true, // Signal that the operation might have succeeded despite verification failure
            questionData: savedQuestion // Include the potentially saved question data
          };
          
          // Increment retry counter
          retryCount++;
          await new Promise(resolve => setTimeout(resolve, retryCount * 1000)); // Exponential backoff
          continue; // Try again
        }
      } catch (apiError) {
        console.error(`API request attempt #${retryCount + 1} failed:`, apiError);
        
        // Store the API error
        lastError = apiError;
        
        // Increment retry counter
        retryCount++;
        
        // If we still have retries left, wait and continue
        if (retryCount < maxRetries) {
          await new Promise(resolve => setTimeout(resolve, retryCount * 1000)); // Exponential backoff
          continue;
        }
        
        // Throw the last error when we've run out of retries
        throw lastError;
      }
    }
    
    // If we get here, all retries have failed
    throw lastError || new Error("Failed to save question after multiple attempts");
  },
  updateQuestion: (questionId, questionData) => {
    console.log(`Updating question ID ${questionId}:`, questionData);
    
    // 인증 토큰 확인
    const token = localStorage.getItem('token');
    if (!token) {
      console.error("No authentication token found");
      return Promise.reject(new Error("인증이 필요합니다. 로그인 해주세요."));
    }
    
    // api 인스턴스를 사용하여 요청
    return api.put(`/api/admin/questions/${questionId}`, questionData, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
      .then(response => {
        console.log(`Question ${questionId} updated successfully:`, response.data);
        return response;
      })
      .catch(error => {
        console.error(`Error updating question ${questionId}:`, error);
        if (error.response) {
          console.error("Response data:", error.response.data);
          console.error("Response status:", error.response.status);
        }
        throw error;
      });
  },
  deleteQuestion: (questionId) => {
    console.log(`Deleting question ID ${questionId}`);
    
    // 인증 토큰 확인
    const token = localStorage.getItem('token');
    if (!token) {
      console.error("No authentication token found");
      return Promise.reject(new Error("인증이 필요합니다. 로그인 해주세요."));
    }
    
    // api 인스턴스를 사용하여 요청
    return api.delete(`/api/admin/questions/${questionId}`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
      .then(response => {
        console.log(`Question ${questionId} deleted successfully`);
        return response;
      })
      .catch(error => {
        console.error(`Error deleting question ${questionId}:`, error);
        throw error;
      });
  },
  uploadQuestions: (formData) => {
    console.log("Uploading questions from file");
    return api.post('/api/admin/questions/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
      .then(response => {
        console.log("Questions uploaded successfully:", response.data);
        return response;
      })
      .catch(error => {
        console.error("Error uploading questions:", error);
        throw error;
      });
  },
  getQuestionStats: () => api.get('/api/admin/stats/questions'),
  getUserStats: () => api.get('/api/admin/stats/users'),
  migrateQuestions: () => {
    console.log("문항 데이터 마이그레이션 시작");
    
    // 인증 토큰 확인
    const token = localStorage.getItem('token');
    if (!token) {
      console.error("No authentication token found");
      return Promise.reject(new Error("인증이 필요합니다. 로그인 해주세요."));
    }
    
    // 백엔드 마이그레이션 API 호출
    return api.post('/api/admin/questions/migrate', {}, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
      .then(response => {
        console.log(`마이그레이션 완료: ${response.data.length}개 문항 처리됨`);
        return response;
      })
      .catch(error => {
        console.error("문항 마이그레이션 중 오류 발생:", error);
        if (error.response) {
          console.error("Response data:", error.response.data);
          console.error("Response status:", error.response.status);
        }
        throw error;
      });
  },
  migrateQuestionsToSqlite: () => {
    console.log("PostgreSQL → SQLite 문항 데이터 마이그레이션 시작");
    
    // 인증 토큰 확인
    const token = localStorage.getItem('token');
    if (!token) {
      console.error("No authentication token found");
      return Promise.reject(new Error("인증이 필요합니다. 로그인 해주세요."));
    }
    
    // 백엔드 PostgreSQL → SQLite 마이그레이션 API 호출
    return api.post('/api/admin/questions/migrate-to-sqlite', {}, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
      .then(response => {
        console.log(`PostgreSQL → SQLite 마이그레이션 완료: ${response.data.length}개 문항 처리됨`);
        return response;
      })
      .catch(error => {
        console.error("PostgreSQL → SQLite 마이그레이션 중 오류 발생:", error);
        if (error.response) {
          console.error("Response data:", error.response.data);
          console.error("Response status:", error.response.status);
        }
        throw error;
      });
  },
};

// Export the api instance as default, along with the other exports
export { adminAPI, assessmentAPI, authAPI, checkBackendHealth };
export default api;
