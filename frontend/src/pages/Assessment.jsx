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
  CircularProgress
} from '@mui/material';
import { Sync as SyncIcon } from '@mui/icons-material';
import DragDrop from '../components/DragDrop';
import OXCheck from '../components/OXCheck';
import SentenceHighlight from '../components/SentenceHighlight';

// 유틸리티 함수들
const safeString = (val) => {
  if (val === null || val === undefined) return '';
  if (typeof val === 'object') return JSON.stringify(val);
  return String(val);
};

export const processSubQuestionData = (subQuestion) => {
  console.log("🔍 processSubQuestionData 호출됨:", subQuestion);
  
  if (!subQuestion) {
    console.warn("❌ subQuestion이 null/undefined입니다");
    return null;
  }
  
  try {
    let processedSubQ = { ...subQuestion };
    console.log("📋 processedSubQ 초기값:", processedSubQ);
    
    // options 필드 처리
    if (typeof processedSubQ.options === 'string') {
      try {
        processedSubQ.options = JSON.parse(processedSubQ.options);
        console.log("✅ options 파싱 성공:", processedSubQ.options);
      } catch (e) {
        console.warn("⚠️ options 파싱 실패:", e);
        processedSubQ.options = [];
      }
    }
    
    // 기타 JSON 필드들 처리
    const jsonFields = ['sources', 'drag_items', 'drop_targets', 'text_sentences'];
    jsonFields.forEach(field => {
      if (typeof processedSubQ[field] === 'string') {
        try {
          processedSubQ[field] = JSON.parse(processedSubQ[field]);
          console.log(`✅ ${field} 파싱 성공:`, processedSubQ[field]);
        } catch (e) {
          console.warn(`⚠️ ${field} 파싱 실패:`, e);
          processedSubQ[field] = [];
        }
      }
    });
    
    console.log("🎯 최종 processedSubQ:", processedSubQ);
    return processedSubQ;
  } catch (error) {
    console.error("❌ 하위 문항 데이터 처리 중 오류:", error);
    return null;
  }
};

const Assessment = () => {
  console.log("🚀 Assessment 컴포넌트 마운트됨!");
  
  // ✅ 1. 모든 Hook을 컴포넌트 최상위에서 무조건 호출
  const { user, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const {
    questions,
    currentQuestion,
    currentQuestionIndex,
    answers,
    loading,
    error,
    setAnswers,
    nextQuestion,
    prevQuestion,
    submitAssessment,
    fetchQuestions,
    startAssessment,
    saveAnswer,
    isOnline,
    hasPendingAnswers,
    syncPendingAnswers
  } = useAssessment();
  
  const [syncButtonLoading, setSyncButtonLoading] = useState(false);
  const [currentData, setCurrentData] = useState({
    prompt: "",
    aiResponse: "",
    sources: [],
    sub_questions: []
  });
  const [activeSourceTab, setActiveSourceTab] = useState(0);

  // ✅ 2. useCallback 정의
  const updateCurrentData = useCallback(() => {
    console.log("🔄 updateCurrentData 호출됨");
    console.log("📊 currentQuestionIndex:", currentQuestionIndex);
    console.log("📋 questions.length:", questions?.length);
    
    if (!questions || questions.length === 0 || currentQuestionIndex === null || currentQuestionIndex === undefined) {
      console.warn("❌ updateCurrentData: 기본 조건 불만족");
      return;
    }
    
    const currentQuestionData = questions[currentQuestionIndex];
    console.log("🎯 선택된 currentQuestionData:", currentQuestionData);
    
    if (!currentQuestionData) {
      console.warn("❌ updateCurrentData: currentQuestionData 없음");
      return;
    }
    
    try {
      const newCurrentData = {
        prompt: currentQuestionData.prompt || currentQuestionData.stem || "",
        aiResponse: currentQuestionData.ai_response || "",
        sources: Array.isArray(currentQuestionData.sources) ? currentQuestionData.sources : [],
        sub_questions: Array.isArray(currentQuestionData.sub_questions) ? currentQuestionData.sub_questions : [],
      };
      
      console.log("✅ 새로운 currentData 설정:", newCurrentData);
      setCurrentData(newCurrentData);
    } catch (err) {
      console.error("❌ 데이터 매핑 중 오류 발생:", err);
    }
  }, [currentQuestionIndex, questions]);

  // ✅ 3. 모든 useEffect를 무조건 호출
  useEffect(() => {
    if (user?.is_admin) {
      navigate('/admin');
    }
  }, [user, navigate]);

  useEffect(() => {
    if (isAuthenticated) {
      fetchQuestions();
    } else {
      navigate('/login');
    }
  }, [isAuthenticated, fetchQuestions, navigate]);
  
  useEffect(() => {
    updateCurrentData();
  }, [currentQuestionIndex, questions, updateCurrentData]);

  // ✅ 4. 이벤트 핸들러 함수들 정의
  const handleAnswerChange = async (subQuestionIndex, value) => {
    if (!currentQuestion) return;
    
    const mainQuestionId = currentQuestion.id;
    setAnswers(prev => ({
      ...prev,
      [mainQuestionId]: {
        ...prev[mainQuestionId],
        [subQuestionIndex]: value
      }
    }));

    try {
      let answerData;
      if (Array.isArray(value)) {
        answerData = {
          sub_question_index: subQuestionIndex,
          highlight_indices: value,
          answer_type: "sentence_highlight"
        };
      } else {
        answerData = {
          sub_question_index: subQuestionIndex,
          user_answer: value
        };
      }
      await saveAnswer(mainQuestionId, answerData);
    } catch (err) {
      console.error("답변 저장 실패:", err);
    }
  };

  const handleSpecialQuestionAnswer = async (value) => {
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
      await saveAnswer(questionId, answerData);
    } catch (saveError) {
      console.error("특수 문항 답변 저장 실패:", saveError);
    }
  };

  const handleSubmit = async () => {
    await submitAssessment();
    navigate('/result');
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

  // ✅ 5. 렌더링 함수 정의
  const renderQuestionByType = () => {
    console.log("🎨 renderQuestionByType 호출됨");
    console.log("📊 currentQuestion:", currentQuestion);
    console.log("📋 currentData:", currentData);
    
    if (!currentQuestion) {
      console.warn("❌ currentQuestion이 없습니다");
      return null;
    }
    
    const questionData = { ...currentQuestion };
    if (currentData.sub_questions?.length > 0) {
      questionData.sub_questions = currentData.sub_questions;
      console.log("✅ sub_questions 추가됨:", questionData.sub_questions);
    }

    console.log("🎯 최종 questionData:", questionData);
    console.log("🔍 question_type:", questionData.question_type);

    switch (questionData.question_type) {
      case 'drag_drop':
        return (
          <DragDrop
            question={questionData}
            onAnswerChange={handleSpecialQuestionAnswer}
            currentAnswer={answers[questionData.id] || null}
          />
        );
      case 'ox_check':
        return (
          <OXCheck
            question={questionData}
            onAnswerChange={handleSpecialQuestionAnswer}
            currentAnswer={answers[questionData.id] || null}
          />
        );
      case 'sentence_highlight':
        return (
          <SentenceHighlight
            questionData={questionData}
            onAnswerChange={handleSpecialQuestionAnswer}
            currentAnswer={answers[questionData.id] || null}
          />
        );
      case 'mcq':
      default:
        if (questionData.sub_questions?.length > 0) {
          return (
            <Box>
              {questionData.sub_questions.map((subQ, index) => {
                const processedSubQ = processSubQuestionData(subQ);
                if (!processedSubQ) return null;

                switch (processedSubQ.question_type) {
                  case 'mcq':
                    return (
                      <Box key={index} sx={{ mb: 3 }}>
                        <Typography variant="h6" gutterBottom>
                          {index + 1}. {safeString(processedSubQ.stem)}
                        </Typography>
                        {Array.isArray(processedSubQ.options) && processedSubQ.options.map((option, optIndex) => (
                          <Button
                            key={optIndex}
                            variant={answers[questionData.id]?.[index] === option ? "contained" : "outlined"}
                            onClick={() => handleAnswerChange(index, option)}
                            sx={{ display: 'block', mb: 1, textAlign: 'left' }}
                            fullWidth
                          >
                            {safeString(option)}
                          </Button>
                        ))}
                      </Box>
                    );
                  case 'sentence_highlight':
                    console.log(`🎯 sentence_highlight 하위문항 ${index} 렌더링:`, processedSubQ);
                    return (
                      <Box key={index} sx={{ mb: 3 }}>
                        <Typography variant="h6" gutterBottom>
                          {index + 1}. {safeString(processedSubQ.stem)}
                        </Typography>
                        <SentenceHighlight
                          questionData={processedSubQ}
                          onAnswerChange={(value) => handleAnswerChange(index, value)}
                          currentAnswer={answers[questionData.id]?.[index] || null}
                        />
                      </Box>
                    );
                  case 'drag_drop':
                    return (
                      <Box key={index} sx={{ mb: 3 }}>
                        <Typography variant="h6" gutterBottom>
                          {index + 1}. {safeString(processedSubQ.stem)}
                        </Typography>
                        <DragDrop
                          question={processedSubQ}
                          onAnswerChange={(value) => handleAnswerChange(index, value)}
                          currentAnswer={answers[questionData.id]?.[index] || null}
                        />
                      </Box>
                    );
                  default:
                    return (
                      <Box key={index} sx={{ mb: 3 }}>
                        <Typography variant="h6" gutterBottom>
                          {index + 1}. {safeString(processedSubQ.stem)}
                        </Typography>
                        <Typography color="text.secondary">
                          지원되지 않는 문항 유형: {processedSubQ.question_type}
                        </Typography>
                      </Box>
                    );
                }
              })}
            </Box>
          );
        } else {
          return (
            <Box>
              <Typography variant="h6" gutterBottom>
                {safeString(questionData.stem || questionData.prompt)}
              </Typography>
              {Array.isArray(questionData.options) && questionData.options.map((option, index) => (
                <Button
                  key={index}
                  variant={answers[questionData.id] === option ? "contained" : "outlined"}
                  onClick={() => handleSpecialQuestionAnswer(option)}
                  sx={{ display: 'block', mb: 1, textAlign: 'left' }}
                  fullWidth
                >
                  {safeString(option)}
                </Button>
              ))}
            </Box>
          );
        }
    }
  };

  // ✅ 6. 모든 Hook 호출 완료 후 조건부 렌더링
  if (loading) {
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

  // ✅ 7. 메인 렌더링
  return (
    <Container maxWidth="xl" sx={{ mt: 2, mb: 4 }}>
      <Box sx={{ display: 'flex', gap: 2, height: 'calc(100vh - 100px)' }}>
        {/* 좌측 텍스트 영역 */}
        <Paper sx={{ flex: 1, p: 3, overflow: 'auto' }}>
          <Typography variant="h5" gutterBottom>
            {safeString(currentData.prompt)}
          </Typography>
          
          <Box sx={{ mt: 3 }}>
            <Tabs 
              value={activeSourceTab} 
              onChange={(e, newValue) => setActiveSourceTab(newValue)}
              variant="scrollable"
              scrollButtons="auto"
            >
              <Tab label="인공지능 답변" />
              {currentData.sources.map((source, index) => (
                <Tab key={index} label={`출처 ${index + 1}`} />
              ))}
            </Tabs>
            
            <Box sx={{ mt: 2, p: 2, bgcolor: 'grey.50', borderRadius: 1, minHeight: 300 }}>
              {activeSourceTab === 0 ? (
                <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                  {safeString(currentData.aiResponse) || "AI 응답을 불러오는 중..."}
                </Typography>
              ) : (
                <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                  {safeString(currentData.sources[activeSourceTab - 1]?.content) || "출처 내용을 불러오는 중..."}
                </Typography>
              )}
            </Box>
          </Box>
        </Paper>

        {/* 우측 문항 영역 */}
        <Paper sx={{ flex: 1, p: 3, overflow: 'auto' }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
            <Typography variant="h6">
              문항 {currentQuestionIndex + 1} / {questions.length}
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
            value={((currentQuestionIndex + 1) / questions.length) * 100}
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
              onClick={prevQuestion}
              disabled={currentQuestionIndex === 0}
            >
              이전 문항
            </Button>
            
            {currentQuestionIndex === questions.length - 1 ? (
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
                onClick={nextQuestion}
                disabled={currentQuestionIndex >= questions.length - 1}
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