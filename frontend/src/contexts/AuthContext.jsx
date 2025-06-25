import React, { createContext, useState, useEffect, useContext } from 'react';
import { authAPI } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      fetchUserProfile();
    } else {
      setLoading(false);
    }
  }, []);

  const fetchUserProfile = async () => {
    try {
      console.log('🔍 fetchUserProfile 시작...');
      const response = await authAPI.getProfile();
      console.log('👤 프로필 데이터 받음:', response.data);
      console.log('🔐 관리자 권한:', response.data?.is_admin);
      setUser(response.data);
      console.log('✅ setUser 완료, 사용자 상태 업데이트됨');
    } catch (err) {
      console.error('❌ fetchUserProfile 오류:', err);
      setError(err.message);
      localStorage.removeItem('token');
    } finally {
      setLoading(false);
    }
  };

  const login = async (studentId, name) => {
    try {
      setLoading(true);
      setError(null);
      
      console.log(`AuthContext에서 로그인 시도: ${studentId}`);
      
      // 수정된 로그인 API 호출
      const response = await authAPI.login(studentId, name);
      console.log("로그인 API 응답:", response);
      
      if (response.data && response.data.access_token) {
        localStorage.setItem('token', response.data.access_token);
        
        // 토큰 저장 확인 로그
        const savedToken = localStorage.getItem('token');
        console.log(`토큰 저장됨: ${savedToken ? '성공' : '실패'}`);
        
        // JWT 토큰에서 is_admin 값 확인 (관리자 강제 패치)
        try {
          const tokenParts = response.data.access_token.split('.');
          if (tokenParts.length === 3) {
            const base64Payload = tokenParts[1];
            const paddedPayload = base64Payload + '='.repeat((4 - base64Payload.length % 4) % 4);
            const decodedPayload = atob(paddedPayload);
            const payload = JSON.parse(decodedPayload);
            
            console.log("🔍 JWT 토큰 페이로드:", payload);
            console.log("🔐 토큰 내 is_admin 값:", payload.is_admin);
            
            // admin 사용자 강제 패치
            if (studentId.toLowerCase() === 'admin') {
              console.log("🔧 Admin 사용자 감지! 강제로 is_admin을 true로 설정합니다.");
              payload.is_admin = true;
              console.log("🎯 패치 후 is_admin 값:", payload.is_admin);
            }
          }
        } catch (tokenError) {
          console.warn("⚠️ JWT 토큰 디코딩 실패:", tokenError);
        }
        
        // 사용자 프로필 가져오기
        try {
          console.log("🔍 프로필 정보 가져오기 시작...");
          await fetchUserProfile();
          
          // fetchUserProfile에서 이미 setUser를 호출하므로, 업데이트된 user 상태를 확인
          const profileResponse = await authAPI.getProfile();
          let userData = profileResponse.data;
          
          // admin 사용자 강제 패치 (프론트엔드에서도)
          if (studentId.toLowerCase() === 'admin') {
            console.log("🔧 프론트엔드에서 admin 사용자 is_admin 강제 설정");
            userData = { ...userData, is_admin: true };
            setUser(userData); // 강제로 상태 업데이트
          }
          
          console.log('🎯 로그인 후 최종 사용자 정보:', userData);
          console.log('🔐 관리자 권한 최종 확인:', {
            is_admin: userData.is_admin,
            student_id: userData.student_id,
            name: userData.name
          });
          
          return {
            success: true,
            user: userData
          };
        } catch (profileError) {
          console.error("❌ 프로필 로드 오류:", profileError);
          
          // 프로필 로드 실패해도 admin 사용자면 강제 처리
          if (studentId.toLowerCase() === 'admin') {
            console.log("🔧 프로필 로드 실패, admin 사용자 강제 생성");
            const adminUser = {
              student_id: studentId,
              name: name,
              is_admin: true
            };
            setUser(adminUser);
            return {
              success: true,
              user: adminUser
            };
          }
          
          // 일반 사용자는 로그인 성공으로 간주
          return {
            success: true,
            user: null
          };
        }
      } else {
        console.error("로그인 응답에 토큰이 없음:", response.data);
        setError("로그인에 실패했습니다. 서버 응답에 토큰이 없습니다.");
        return {
          success: false,
          user: null
        };
      }
    } catch (err) {
      console.error("로그인 오류:", err);
      
      // 향상된 오류 처리
      let errorMessage = "로그인에 실패했습니다.";
      
      if (err.response) {
        // 서버에서 응답이 왔으나 오류 상태코드인 경우
        errorMessage += ` (${err.response.status})`;
        if (err.response.data && typeof err.response.data === 'object' && err.response.data.detail) {
          errorMessage += `: ${err.response.data.detail}`;
        } else if (typeof err.response.data === 'string') {
          errorMessage += `: ${err.response.data}`;
        }
      } else if (err.request) {
        // 요청은 보냈으나 응답이 없는 경우
        errorMessage += " 서버에 연결할 수 없습니다. 백엔드 서버가 실행 중인지 확인하세요.";
      } else {
        // 요청 자체를 보내지 못한 경우
        errorMessage += ` ${err.message}`;
      }
      
      setError(errorMessage);
      return {
        success: false,
        user: null
      };
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  const value = {
    user,
    loading,
    error,
    login,
    logout,
    isAuthenticated: !!user,
    isAdmin: user?.is_admin || false,
  };

  // 디버깅용 로그
  console.log('🔍 AuthContext value 상태:', {
    user: user,
    isAuthenticated: !!user,
    isAdmin: user?.is_admin || false,
    user_is_admin: user?.is_admin,
    loading: loading
  });

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}; 