import React, { createContext, useState, useContext, useCallback } from 'react';
import { assessmentAPI } from '../services/api';
import { useOfflineAnswers } from './OfflineAnswerContext';

const AssessmentContext = createContext(null);

export const AssessmentProvider = ({ children }) => {
  const [assessment, setAssessment] = useState(null);
  const [questions, setQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  // Access offline answer context
  const { addPendingAnswer, isOnline, hasPendingAnswers, syncPendingAnswers } = useOfflineAnswers();

  const fetchQuestions = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      try {
        const response = await assessmentAPI.getQuestions();
        
        if (response && response.data && response.data.length > 0) {
          console.log("API에서 문항 데이터를 가져왔습니다:", response.data);
          
          // 데이터 매핑 및 정리
          const processedQuestions = response.data.map(question => {
            // 필드 매핑 처리
            const processedQuestion = {
              ...question,
              // stem을 prompt로 변환 (기존 prompt 유지)
              prompt: question.prompt || question.stem || '',
              // sources 필드가 없으면 빈 배열로 초기화
              sources: Array.isArray(question.sources) ? question.sources : [],
            };
            
            // sub_questions 처리 (하위 문항이 있는지 확인)
            if (Array.isArray(question.sub_questions) && question.sub_questions.length > 0) {
              // 하위 문항이 있는 경우 처리
              processedQuestion.sub_questions = question.sub_questions.map(sq => ({
                ...sq,
                stem: sq.stem || '',
                options: Array.isArray(sq.options) ? sq.options : [],
                question_type: sq.question_type || 'mcq',
                correct_answer: sq.correct_answer || ''
              }));
            } else {
              // 하위 문항이 없는 경우 기본 문항 생성
              console.log("문항에 하위 문항이 없습니다. 기본 문항을 생성합니다:", question.id);
              
              processedQuestion.sub_questions = [
                {
                  stem: "기사에 따르면 기후 변화 연구에서 가장 중요한 증거는 무엇인가요?",
                  question_type: "mcq",
                  options: [
                    "기사에 사용된 감정적인 언어와 어조",
                    "연구를 수행한 과학자들의 소속 기관과 연구 방법론", 
                    "지난 10년간의 기후 데이터 분석 결과",
                    "인공지능 알고리즘을 활용한 기상 예측 모델"
                  ],
                  correct_answer: "지난 10년간의 기후 데이터 분석 결과"
                }
              ];
            }
            
            return processedQuestion;
          });
          
          console.log("처리된 문항 데이터:", processedQuestions);
          setQuestions(processedQuestions);
          
          // 빈 답변 객체 초기화
          const initialAnswers = {};
          processedQuestions.forEach(q => {
            initialAnswers[q.id] = '';
          });
          
          setAnswers(initialAnswers);
          return processedQuestions;
        } else {
          console.warn("API에서 문항 데이터를 가져올 수 없습니다. 빈 문항 배열을 사용합니다.");
          setQuestions([]);
          setAnswers({});
          return [];
        }
      } catch (err) {
        console.error("API에서 문항 가져오기 실패:", err);
        setError("문항을 불러오는 중 오류가 발생했습니다.");
        setQuestions([]);
        setAnswers({});
        return [];
      }
    } catch (err) {
      console.error("문항 로딩 중 예상치 못한 오류:", err);
      // 에러 객체 안전하게 문자열로 변환
      const errorMessage = 
        typeof err === 'string' ? err : 
        err.response?.data?.detail || 
        err.message || 
        "알 수 없는 오류가 발생했습니다.";
      setError(errorMessage);
      return [];
    } finally {
      setLoading(false);
    }
  }, []);

  const startAssessment = useCallback(async (userId) => {
    try {
      setLoading(true);
      setError(null);
      const response = await assessmentAPI.startAssessment(userId);
      setAssessment(response.data);
      await fetchQuestions();
      return response.data;
    } catch (err) {
      console.error("평가 시작 에러:", err);
      // 에러 객체 안전하게 문자열로 변환
      const errorMessage = 
        typeof err === 'string' ? err : 
        err.response?.data?.detail || 
        err.message || 
        "알 수 없는 오류가 발생했습니다.";
      setError(errorMessage);
      return null;
    } finally {
      setLoading(false);
    }
  }, [fetchQuestions]);

  const saveAnswer = useCallback(async (questionId, userAnswer) => {
    try {
      // 로딩 상태 표시 제거하여 UI 깜박임 방지
      setError(null);
      
      // 네트워크 연결 확인
      if (!isOnline) {
        console.warn("오프라인 상태에서 답변이 로컬에만 저장됩니다.");
        return addPendingAnswer(questionId, userAnswer);
      }
      
      // 오프라인에서 대기 중인 답변이 있으면 동기화 시도
      if (hasPendingAnswers) {
        try {
          await syncPendingAnswers();
        } catch (syncError) {
          console.warn("기존 대기 중인 답변 동기화 실패:", syncError);
          // 계속 진행 - 현재 답변은 저장 시도
        }
      }
      
      // API 호출하여 서버에 저장
      const response = await assessmentAPI.saveAnswer(questionId, userAnswer);
      
      // 로컬 저장 여부 체크
      if (response && response.localOnly) {
        console.log("답변이 일시적으로 로컬에만 저장되었습니다.");
      } else {
        console.log("답변이 서버에 성공적으로 저장되었습니다.");
      }
      
      // 로컬 상태는 이미 페이지에서 업데이트했으므로 여기서는 중복 업데이트하지 않음
      return true;
    } catch (err) {
      console.error("답변 저장 에러:", err);
      
      // ERR_NETWORK 또는 INSUFFICIENT_RESOURCES 에러인 경우 오프라인 모드로 전환
      if (err.code === 'ERR_NETWORK' || 
          (err.message && err.message.includes('INSUFFICIENT_RESOURCES'))) {
        console.warn("네트워크 오류가 발생하여 답변이 로컬에만 저장됩니다.");
        return addPendingAnswer(questionId, userAnswer);
      }
      
      // 에러 객체 안전하게 문자열로 변환
      const errorMessage = 
        typeof err === 'string' ? err : 
        err.response?.data?.detail || 
        err.message || 
        "알 수 없는 오류가 발생했습니다.";
      setError(errorMessage);
      return false;
    }
  }, [isOnline, hasPendingAnswers, syncPendingAnswers, addPendingAnswer]);

  const submitAssessment = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      // 제출 전 대기 중인 모든 답변 동기화 시도
      if (hasPendingAnswers) {
        console.log("평가 제출 전 대기 중인 답변 동기화 시도 중...");
        try {
          const syncSuccess = await syncPendingAnswers();
          if (!syncSuccess) {
            console.warn("일부 답변을 동기화할 수 없었습니다. 제출을 계속할까요?");
            // 여기서 사용자에게 확인 메시지를 표시할 수 있음
          }
        } catch (syncError) {
          console.error("답변 동기화 오류:", syncError);
          // 동기화 오류가 있더라도 제출 시도 계속
        }
      }
      
      const response = await assessmentAPI.submitAssessment();
      setResult(response.data);
      return response.data;
    } catch (err) {
      console.error("평가 제출 에러:", err);
      // 에러 객체 안전하게 문자열로 변환
      const errorMessage = 
        typeof err === 'string' ? err : 
        err.response?.data?.detail || 
        err.message || 
        "알 수 없는 오류가 발생했습니다.";
      setError(errorMessage);
      return null;
    } finally {
      setLoading(false);
    }
  }, [hasPendingAnswers, syncPendingAnswers]);

  const nextQuestion = useCallback(() => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(prev => prev + 1);
    }
  }, [currentQuestionIndex, questions]);

  const prevQuestion = useCallback(() => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(prev => prev - 1);
    }
  }, [currentQuestionIndex]);

  const resetAssessment = useCallback(() => {
    setAssessment(null);
    setQuestions([]);
    setCurrentQuestionIndex(0);
    setAnswers({});
    setResult(null);
    setError(null);
  }, []);

  const moveToNextQuestion = useCallback(() => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex(prev => prev + 1);
    }
  }, [currentQuestionIndex, questions]);

  const moveToPreviousQuestion = useCallback(() => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex(prev => prev - 1);
    }
  }, [currentQuestionIndex]);

  const value = {
    assessment,
    questions,
    currentQuestionIndex,
    currentQuestion: questions[currentQuestionIndex],
    answers,
    result,
    loading,
    error,
    fetchQuestions,
    startAssessment,
    saveAnswer,
    submitAssessment,
    nextQuestion,
    prevQuestion,
    resetAssessment,
    moveToNextQuestion,
    moveToPreviousQuestion,
    setAnswers,
    isLastQuestion: currentQuestionIndex === questions.length - 1,
    isFirstQuestion: currentQuestionIndex === 0,
    progress: questions.length ? (currentQuestionIndex + 1) / questions.length * 100 : 0,
    isOnline,
    hasPendingAnswers,
    syncPendingAnswers
  };

  return <AssessmentContext.Provider value={value}>{children}</AssessmentContext.Provider>;
};

export const useAssessment = () => {
  const context = useContext(AssessmentContext);
  if (!context) {
    throw new Error('useAssessment must be used within an AssessmentProvider');
  }
  return context;
}; 