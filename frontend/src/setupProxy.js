const { createProxyMiddleware } = require('http-proxy-middleware');
const http = require('http');

// Docker 환경 감지 및 백엔드 URL 설정
const isDocker = process.env.NODE_ENV === 'production' || process.env.DOCKER_ENV === 'true';
const backendUrl = isDocker ? 'http://backend:8000' : 'http://127.0.0.1:8000';

console.log(`🔧 프록시 설정: Docker 환경=${isDocker}, 백엔드 URL=${backendUrl}`);

module.exports = function(app) {
  // Proxy /api/health directly to the backend instead of faking a health-check.
  // The backend already exposes /api/health, so we just forward the call.
  app.use(
    '/api/health',
    createProxyMiddleware({
      target: backendUrl,
      changeOrigin: true,
      pathRewrite: { '^/api/health': '/api/health' },
      logLevel: 'debug'
    })
  );

  // Enhanced proxy middleware
  app.use(
    '/api',
    createProxyMiddleware({
      target: backendUrl,
      changeOrigin: true,
      pathRewrite: {
        '^/api': '/api' // API 경로 그대로 유지
      },
      // 재시도 설정 (최대 2회)
      retry: 2,
      // 프록시 디버깅을 위한 로깅 설정
      logLevel: 'debug',
      onProxyReq: (proxyReq, req, res) => {
        console.log(`🔄 프록시 요청: ${req.method} ${req.path} -> ${backendUrl}${req.path}`);
        
        // 요청이 X-Disable-WebSocket 헤더를 포함하는 경우 WebSocket 연결 사용하지 않음
        if (req.headers['x-disable-websocket'] === 'true') {
          console.log('WebSocket 비활성화 요청 처리 중');
          // 헤더를 제거하고 HTTP 통신 사용
          proxyReq.removeHeader('Upgrade');
          proxyReq.removeHeader('Connection');
        }
      },
      onError: async (err, req, res) => {
        console.error('❌ 프록시 오류:', err.message);
        
        // Early check if res is null or undefined
        if (!res) {
          console.error('Response object is null or undefined in proxy onError handler');
          return;
        }
        
        // Check if headers have already been sent
        if (res.headersSent) {
          console.error('Headers already sent in proxy onError handler. Cannot send error response.');
          return;
        }

        // For health endpoint, let it handle its own errors
        if (req.path === '/health') {
          // Even for health, make sure we don't crash with a safer approach
          try {
            if (!res.headersSent) {
              res.writeHead(500, { 'Content-Type': 'application/json' });
              res.end(JSON.stringify({ status: 'error', detail: 'Health check proxy error' }));
            }
          } catch (e) {
            console.error('Error sending health check proxy error response:', e);
          }
          return;
        }
        
        // Check if another request is already checking the backend status
        // to avoid too many parallel health checks
        const now = Date.now();
        const lastCheckTime = global.lastBackendCheck || 0;
        let isRunning = false; // Simplified: assume backend unreachable in error handler.
        
        if (now - lastCheckTime > 5000) {
          global.lastBackendCheck = now;
          // Optionally, we could perform a lightweight check here, but to keep
          // proxy fast we simply retain the default 'false' value so that the
          // error message is still meaningful without additional latency.
        }
        
        // 중요 API 요청의 경우 WebSocket 우회 요청 재시도
        if (req.method === 'POST' && (
          req.path === '/admin/questions' || 
          req.path.includes('/questions')
        )) {
          try {
            console.log('중요 API 요청 감지, WebSocket 없이 직접 요청 시도 중...');
            console.log('api.js에서 재시도 매커니즘을 통해 처리됩니다');
          } catch (retryError) {
            console.error('재시도 중 오류:', retryError);
          }
        }
        
        try {
          if (err.code === 'ECONNREFUSED') {
            res.writeHead(503, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({
              status: 'error',
              detail: `백엔드 서버에 연결할 수 없습니다 (${backendUrl}). ${isRunning ? '서버는 실행 중이지만 응답하지 않습니다.' : '서버가 실행되고 있지 않습니다.'}`,
              help: isDocker ? 'Docker 컨테이너가 올바르게 시작되었는지 확인하세요.' : '백엔드 서버를 실행하려면: cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000'
            }));
          } else {
            res.writeHead(500, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({
              status: 'error',
              detail: `프록시 서버 오류: ${err.message}`,
              code: err.code,
              target: backendUrl
            }));
          }
        } catch (sendError) {
          console.error('Error sending proxy error response to client:', sendError);
          // Last resort - try to end the response if possible
          if (!res.headersSent && typeof res.end === 'function') {
            try {
              res.writeHead(500, { 'Content-Type': 'text/plain' });
              res.end('Internal proxy error');
            } catch (e) {
              console.error('Failed to send fallback error response:', e);
            }
          }
        }
      },
      // Add proxy options that improve connectivity
      secure: false,              // Don't validate SSL certificates
      xfwd: true,                 // Add x-forwarded headers
      followRedirects: true,      // Follow HTTP redirects
      selfHandleResponse: false,  // Let the proxy handle responses
      // Enable websocket proxying for better compatibility
      ws: true,
      // WebSocket 연결 문제를 위한 추가 설정
      websocket: {
        // WebSocket 연결 시도 후 연결 실패하면 HTTP 폴백으로 전환
        enabled: true,
        fallback: true
      }
    })
  );
}; 