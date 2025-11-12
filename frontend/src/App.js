import React, { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, useNavigate, useLocation } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { AssessmentProvider } from './contexts/AssessmentContext';
import { OfflineAnswerProvider } from './contexts/OfflineAnswerContext';

// Pages
import Login from './pages/Login';
import Assessment from './pages/Assessment';
import Results from './pages/Results';
import AdminDashboard from './pages/admin/Dashboard';
import QuestionManagement from './pages/admin/QuestionManagement';

const theme = createTheme({
  palette: {
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#dc004e',
    },
  },
  typography: {
    fontFamily: [
      'Noto Sans KR',
      '-apple-system',
      'BlinkMacSystemFont',
      'Segoe UI',
      'Roboto',
      'sans-serif',
    ].join(','),
  },
});

// 권한 기반 자동 리다이렉트 컴포넌트
const AuthRedirect = () => {
  console.log('🏗️ AuthRedirect 컴포넌트 마운트됨!');
  
  const { user, loading, isAuthenticated, isAdmin } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  console.log('🎯 AuthRedirect 렌더링:', {
    user,
    loading,
    isAuthenticated,
    isAdmin,
    currentPath: location.pathname
  });

  useEffect(() => {
    console.log('🔄 AuthRedirect 체크 시작');
    console.log('📍 현재 위치:', location.pathname);
    console.log('👤 사용자 정보:', user);
    console.log('🔐 관리자 권한:', isAdmin);
    console.log('📈 로딩 상태:', loading);
    console.log('🔑 인증 상태:', isAuthenticated);

    if (loading) {
      console.log('⏳ 아직 로딩 중이므로 대기...');
      return;
    }

    if (!isAuthenticated) {
      console.log('❌ 인증되지 않음, 로그인 페이지로 이동');
      if (location.pathname !== '/login' && location.pathname !== '/') {
        navigate('/login');
      }
      return;
    }

    // 인증된 사용자
    if (isAuthenticated && user) {
      console.log('✅ 인증된 사용자, 권한 확인 중...');
      
      if (user.is_admin === true) {
        console.log('🔑 관리자 확인됨!');
        
        // 관리자가 로그인/Assessment 페이지에 있다면 관리자 페이지로 리다이렉트
        if (location.pathname === '/login' || 
            location.pathname === '/' || 
            location.pathname === '/assessment') {
          console.log('🎯 관리자를 관리자 대시보드로 리다이렉트: /admin');
          navigate('/admin');
        }
      } else {
        console.log('👨‍🎓 일반 사용자 확인됨');
        
        // 일반 사용자가 관리자 페이지에 있다면 평가 페이지로 리다이렉트
        if (location.pathname.startsWith('/admin')) {
          console.log('🎯 일반 사용자를 평가 페이지로 리다이렉트: /assessment');
          navigate('/assessment');
        } else if (location.pathname === '/login' || location.pathname === '/') {
          console.log('🎯 일반 사용자를 평가 페이지로 리다이렉트: /assessment');
          navigate('/assessment');
        }
      }
    }
  }, [user, loading, isAuthenticated, isAdmin, location.pathname, navigate]);

  return null; // 이 컴포넌트는 렌더링하지 않음
};

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AuthProvider>
        <OfflineAnswerProvider>
          <AssessmentProvider>
            <Router>
              <div className="App">
                <AuthRedirect />
                <Routes>
                  <Route path="/" element={<Login />} />
                  <Route path="/login" element={<Login />} />
                  <Route path="/assessment" element={<Assessment />} />
                  <Route path="/result" element={<Results />} />
                  <Route path="/admin" element={<AdminDashboard />} />
                  <Route path="/admin/questions" element={<QuestionManagement />} />
                </Routes>
              </div>
            </Router>
          </AssessmentProvider>
        </OfflineAnswerProvider>
      </AuthProvider>
    </ThemeProvider>
  );
}

export default App; 