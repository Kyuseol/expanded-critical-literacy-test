import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { useAssessment } from '../contexts/AssessmentContext';
import { 
  Box, 
  Container, 
  Typography, 
  Paper, 
  Button, 
  LinearProgress, 
  Alert,
  Tabs,
  Tab,
  IconButton,
  CircularProgress,
  TextField
} from '@mui/material';
import { Sync as SyncIcon, Logout as LogoutIcon } from '@mui/icons-material';
import DragDrop from '../components/DragDrop';
import OXCheck from '../components/OXCheck';
import SentenceHighlight from '../components/SentenceHighlight';

// 유틸리티 함수들
const safeString = (val) => {
  if (val === null || val === undefined) return '';
  if (typeof val === 'object') return JSON.stringify(val);
  return String(val);
};

const Assessment = () => {
  console.log("🚀 Assessment 컴포넌트 마운트됨!");
  
  // ✅ 1. 모든 Hook을 컴포넌트 최상위에서 무조건 호출
  const { user, isAuthenticated, logout } = useAuth();
  const navigate = useNavigate();

  const {
    loading,
    error,
    isOnline,
    hasPendingAnswers,
    syncPendingAnswers
  } = useAssessment();
  
  const [syncButtonLoading, setSyncButtonLoading] = useState(false);
  const [activeSourceTab, setActiveSourceTab] = useState(0);
  
  // 개별 문항 관리 상태
  const [individualQuestions, setIndividualQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [loadingQuestions, setLoadingQuestions] = useState(true);

  // ✅ 2. 모든 useEffect를 무조건 호출
  useEffect(() => {
    if (user?.is_admin) {
      navigate('/admin');
    }
  }, [user, navigate]);

  useEffect(() => {
    if (isAuthenticated) {
      fetchIndividualQuestions();
    } else {
      navigate('/login');
    }
  }, [isAuthenticated, navigate]);

  // 개별 문항 가져오기
  const fetchIndividualQuestions = async () => {
    try {
      setLoadingQuestions(true);
      const response = await fetch('http://localhost:8000/api/assessment/individual-questions');
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      setIndividualQuestions(data);
      console.log(`🔍 개별 문항 ${data.length}개 로드 완료`);
    } catch (error) {
      console.error('개별 문항 로드 실패:', error);
    } finally {
      setLoadingQuestions(false);
    }
  };

  const currentQuestion = individualQuestions[currentQuestionIndex] || null;

  // ✅ 3. 이벤트 핸들러 함수들 정의
  const handleAnswerChange = async (value) => {
    if (!currentQuestion) return;
    
    const questionId = currentQuestion.id;
    setAnswers(prev => ({ ...prev, [questionId]: value }));

    try {
      let answerData;
      if (Array.isArray(value)) {
        answerData = {
          highlight_indices: value,
          answer_type: "sentence_highlight",
          user_answer: value.sort((a, b) => a - b).join(',')
        };
      } else {
        answerData = { user_answer: value };
      }
      
      // 원본 문항 ID를 사용하여 답변 저장
      const originalQuestionId = currentQuestion.original_id || currentQuestion.id;
      const saveResponse = await fetch(`http://localhost:8000/api/assessment/answer/${originalQuestionId}`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(answerData)
      });
      
      if (!saveResponse.ok) {
        throw new Error('답변 저장 실패');
      }
      
    } catch (saveError) {
      console.error("답변 저장 실패:", saveError);
    }
  };

  const handleNext = () => {
    if (currentQuestionIndex < individualQuestions.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
      setActiveSourceTab(0); // 새 문항으로 이동 시 첫 번째 탭으로 초기화
    }
  };

  const handlePrev = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(currentQuestionIndex - 1);
      setActiveSourceTab(0); // 새 문항으로 이동 시 첫 번째 탭으로 초기화
    }
  };

  const handleSubmit = async () => {
    try {
      const response = await fetch('http://localhost:8000/api/assessment/submit', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        }
      });
      
      if (response.ok) {
        navigate('/result');
      } else {
        throw new Error('제출 실패');
      }
    } catch (error) {
      console.error('평가 제출 실패:', error);
      alert('평가 제출에 실패했습니다. 다시 시도해주세요.');
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const handleSyncClick = async () => {
    if (!hasPendingAnswers || !isOnline) return;
    setSyncButtonLoading(true);
    try {
      await syncPendingAnswers();
    } catch (err) {
      console.error("동기화 실패:", err);
    } finally {
      setSyncButtonLoading(false);
    }
  };

  // ✅ 4. 렌더링 함수 정의
  const renderQuestionByType = () => {
    if (!currentQuestion) {
      return <Alert severity="warning">문항을 불러오는 중입니다...</Alert>;
    }

    const answerKey = currentQuestion.id;
    const currentAnswer = answers[answerKey] || null;
    
    switch (currentQuestion.question_type) {
      case 'drag_drop':
        return (
          <DragDrop
            question={currentQuestion}
            onAnswerChange={handleAnswerChange}
            currentAnswer={currentAnswer}
          />
        );
      case 'ox_check':
        return (
          <OXCheck
            question={currentQuestion}
            onAnswerChange={handleAnswerChange}
            currentAnswer={currentAnswer}
          />
        );
      case 'sentence_highlight':
        return (
          <SentenceHighlight
            questionData={currentQuestion}
            onAnswerChange={handleAnswerChange}
            currentAnswer={currentAnswer}
          />
        );
      case 'mcq':
      default:
        if (Array.isArray(currentQuestion.options) && currentQuestion.options.length > 0) {
          return (
            <Box>
              <Typography variant="h6" gutterBottom>
                {safeString(currentQuestion.stem)}
              </Typography>
              {currentQuestion.options.map((option, index) => (
                <Button
                  key={index}
                  variant={currentAnswer === option ? "contained" : "outlined"}
                  onClick={() => handleAnswerChange(option)}
                  sx={{ display: 'block', mb: 1, textAlign: 'left' }}
                  fullWidth
                >
                  {safeString(option)}
                </Button>
              ))}
            </Box>
          );
        } else {
          return (
            <Box>
              <Typography variant="h6" gutterBottom>
                {safeString(currentQuestion.stem)}
              </Typography>
              <Typography color="text.secondary">
                선택지가 없습니다. 관리자에게 문의하세요.
              </Typography>
            </Box>
          );
        }
    }
  };

  // ✅ 5. 모든 Hook 호출 완료 후 조건부 렌더링
  if (loading || loadingQuestions) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4, textAlign: 'center' }}>
        <CircularProgress />
        <Typography variant="h6" sx={{ mt: 2 }}>
          평가를 준비하고 있습니다...
        </Typography>
      </Container>
    );
  }
  
  if (user?.is_admin) {
    return <div>관리자 페이지로 이동 중...</div>;
  }

  if (error) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4 }}>
        <Alert severity="error">
          오류가 발생했습니다: {error}
        </Alert>
      </Container>
    );
  }

  if (!currentQuestion) {
    return (
      <Container maxWidth="lg" sx={{ mt: 4 }}>
        <Alert severity="warning">
          문항을 불러오는 중입니다. 잠시 후 새로고침 해주세요.
        </Alert>
      </Container>
    );
  }

  const totalQuestions = individualQuestions.length;
  const overallProgress = totalQuestions > 0 ? ((currentQuestionIndex + 1) / totalQuestions) * 100 : 0;
  
  const isLastQuestion = currentQuestionIndex === totalQuestions - 1;

  // ✅ 6. 메인 렌더링
  return (
    <Container maxWidth="xl" sx={{ mt: 2, mb: 4 }}>
      {/* 상단 로그아웃 버튼 */}
      <Box sx={{ display: 'flex', justifyContent: 'flex-end', mb: 2 }}>
        <Button
          variant="outlined"
          startIcon={<LogoutIcon />}
          onClick={handleLogout}
          sx={{ mb: 2 }}
        >
          로그아웃
        </Button>
      </Box>

      <Box sx={{ display: 'flex', gap: 2, height: 'calc(100vh - 150px)' }}>
        {/* 좌측 텍스트 영역 */}
        <Paper sx={{ flex: 1, p: 3, overflow: 'auto' }}>
          <Typography variant="h5" gutterBottom>
            {safeString(currentQuestion.title)}
          </Typography>
          
          <Box sx={{ mt: 3 }}>
            <Tabs 
              value={activeSourceTab} 
              onChange={(e, newValue) => setActiveSourceTab(newValue)}
              variant="scrollable"
              scrollButtons="auto"
            >
              <Tab label="인공지능 답변" />
              {currentQuestion.sources && Array.isArray(currentQuestion.sources) && 
               currentQuestion.sources.map((source, index) => (
                <Tab key={index} label={`출처 ${index + 1}`} />
              ))}
            </Tabs>
            
            <Box sx={{ mt: 2, p: 2, bgcolor: 'grey.50', borderRadius: 1, minHeight: 300 }}>
              {activeSourceTab === 0 ? (
                <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                  {safeString(currentQuestion.ai_response) || "AI 응답을 불러오는 중..."}
                </Typography>
              ) : (
                <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                  {currentQuestion.sources && currentQuestion.sources[activeSourceTab - 1] ? 
                   safeString(currentQuestion.sources[activeSourceTab - 1].content) : 
                   "출처 내용을 불러오는 중..."}
                </Typography>
              )}
            </Box>
          </Box>
        </Paper>

        {/* 우측 문항 영역 */}
        <Paper sx={{ flex: 1, p: 3, overflow: 'auto' }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
            <Typography variant="h6">
              문항 {currentQuestionIndex + 1} / {totalQuestions}
            </Typography>
            
            {hasPendingAnswers && (
              <IconButton 
                onClick={handleSyncClick}
                disabled={!isOnline || syncButtonLoading}
                color="warning"
                title="오프라인 답변 동기화"
              >
                {syncButtonLoading ? <CircularProgress size={24} /> : <SyncIcon />}
              </IconButton>
            )}
          </Box>

          <LinearProgress 
            variant="determinate" 
            value={overallProgress}
            sx={{ mb: 3 }}
          />

          {!isOnline && (
            <Alert severity="warning" sx={{ mb: 2 }}>
              오프라인 모드입니다. 답변은 로컬에 저장되며 온라인 연결 시 동기화됩니다.
            </Alert>
          )}

          <Box sx={{ mb: 3 }}>
            {renderQuestionByType()}
          </Box>

          <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 4 }}>
            <Button 
              variant="outlined" 
              onClick={handlePrev}
              disabled={currentQuestionIndex === 0}
            >
              이전 문항
            </Button>
            
            {isLastQuestion ? (
              <Button 
                variant="contained" 
                color="primary"
                onClick={handleSubmit}
              >
                평가 완료
              </Button>
            ) : (
              <Button 
                variant="contained" 
                onClick={handleNext}
                disabled={currentQuestionIndex >= totalQuestions - 1}
              >
                다음 문항
              </Button>
            )}
          </Box>
        </Paper>
      </Box>
    </Container>
  );
};

export default Assessment; 