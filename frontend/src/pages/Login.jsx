import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { 
  Box, 
  Container, 
  Typography, 
  TextField, 
  Button, 
  Paper, 
  Alert,
  CircularProgress
} from '@mui/material';

const Login = () => {
  const [studentId, setStudentId] = useState('');
  const [name, setName] = useState('');
  const [formError, setFormError] = useState('');
  const { login, loading, error, user } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // 입력 검증
    if (!studentId.trim()) {
      setFormError('학번을 입력해주세요.');
      return;
    }
    if (!name.trim()) {
      setFormError('이름을 입력해주세요.');
      return;
    }
    
    setFormError('');
    console.log(`🚀 Login 컴포넌트에서 로그인 시도: ${studentId}`);
    
    const result = await login(studentId, name);
    console.log('🎭 Login 결과:', result);
    
    if (result.success) {
      console.log('✅ 로그인 성공, 사용자 정보 확인 중...');
      console.log('👤 로그인 결과 사용자 정보:', result.user);
      
      // admin 사용자 강제 패치
      let finalUser = result.user;
      if (studentId.toLowerCase() === 'admin') {
        console.log('🔧 Login 컴포넌트에서 admin 사용자 강제 패치');
        finalUser = { ...result.user, is_admin: true };
      }
      
      console.log('🎯 최종 사용자 정보:', finalUser);
      console.log('🔐 관리자 권한 체크:', {
        student_id: finalUser?.student_id,
        is_admin: finalUser?.is_admin,
        is_admin_type: typeof finalUser?.is_admin
      });
      
      // 관리자 여부에 따른 즉시 리다이렉트 (setTimeout 제거)
      if (finalUser?.is_admin === true || studentId.toLowerCase() === 'admin') {
        console.log('🔑 관리자로 확인됨, 관리자 대시보드로 즉시 이동: /admin');
        navigate('/admin');
      } else {
        console.log('👨‍🎓 일반 사용자로 확인됨, 평가 페이지로 이동: /assessment');
        navigate('/assessment');
      }
    } else {
      console.log('❌ 로그인 실패:', result);
    }
  };

  return (
    <Container maxWidth="sm">
      <Box sx={{ mt: 8, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <Paper elevation={3} sx={{ p: 4, width: '100%' }}>
          <Typography component="h1" variant="h4" align="center" gutterBottom>
            리터러시 평가 서비스
          </Typography>
          
          <Typography variant="body1" align="center" sx={{ mb: 3 }}>
            학번과 이름을 입력하여 평가를 시작하세요.
          </Typography>
          
          {(error || formError) && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {formError || error}
            </Alert>
          )}
          
          <Box component="form" onSubmit={handleSubmit} sx={{ mt: 1 }}>
            <TextField
              margin="normal"
              required
              fullWidth
              id="studentId"
              label="학번"
              name="studentId"
              autoComplete="student-id"
              autoFocus
              value={studentId}
              onChange={(e) => setStudentId(e.target.value)}
              disabled={loading}
            />
            <TextField
              margin="normal"
              required
              fullWidth
              name="name"
              label="이름"
              id="name"
              autoComplete="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              disabled={loading}
            />
            <Button
              type="submit"
              fullWidth
              variant="contained"
              sx={{ mt: 3, mb: 2, py: 1.5 }}
              disabled={loading}
            >
              {loading ? <CircularProgress size={24} /> : '평가 시작하기'}
            </Button>
          </Box>
        </Paper>
      </Box>
    </Container>
  );
};

export default Login; 