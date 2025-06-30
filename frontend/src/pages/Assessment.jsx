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
  TextField,
  AlertTitle
} from '@mui/material';
import { Sync as SyncIcon, Logout as LogoutIcon } from '@mui/icons-material';
import DragDrop from '../components/DragDrop';
import OXCheck from '../components/OXCheck';
import SentenceHighlight from '../components/SentenceHighlight';
import SafeHTMLRenderer from '../components/common/SafeHTMLRenderer';

// API URL 설정
const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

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

  // 중복된 HTML 엘리먼트 제거
  useEffect(() => {
    const removeDuplicateElements = () => {
      try {
        // XPath: /html/body/div/div/div/div[2]/div[2]/div[2]/div/div[2]/div/h6
        // CSS 선택자로 변환하여 해당 엘리먼트 찾기
        const duplicateElements = document.querySelectorAll('h6.MuiTypography-h6');
        
        duplicateElements.forEach((element) => {
          // 특정 중복 내용이 포함된 h6 엘리먼트만 제거
          const textContent = element.textContent || '';
          const innerHTML = element.innerHTML || '';
          
          console.log('🔍 h6 엘리먼트 검사:', {
            textLength: textContent.length,
            htmlLength: innerHTML.length,
            preview: textContent.substring(0, 100) + '...'
          });
          
          // 문항 10번 중복 엘리먼트 제거 (인문 영역)
          if ((textContent.includes('수민이는 다산의 사상에 대한 보고서를 작성하던 중') || 
               innerHTML.includes('수민이는 다산의 사상에 대한 보고서를 작성하던 중')) && 
              (textContent.includes('보기') || innerHTML.includes('보기') || 
               textContent.includes('＜보기＞') || innerHTML.includes('＜보기＞') ||
               innerHTML.includes('&lt;보기&gt;')) && 
              (textContent.includes('다산 정약용의 이단론') || innerHTML.includes('다산 정약용의 이단론'))) {
            console.log('🗑️ 문항 10번 중복된 h6 엘리먼트 제거:', element);
            element.remove();
          }
          
          // 문항 8번 중복 엘리먼트 제거 (사회 영역)
          else if ((textContent.includes('지은이는 다음과 같은 선생님의 조언에 따라') || 
                    innerHTML.includes('지은이는 다음과 같은 선생님의 조언에 따라')) && 
                   (textContent.includes('선생님의 조언') || innerHTML.includes('선생님의 조언') ||
                    textContent.includes('＜선생님의 조언＞') || innerHTML.includes('＜선생님의 조언＞') ||
                    innerHTML.includes('&lt;선생님의 조언&gt;')) && 
                   (textContent.includes('출처 검증 텍스트') || innerHTML.includes('출처 검증 텍스트') ||
                    textContent.includes('＜출처 검증 텍스트＞') || innerHTML.includes('＜출처 검증 텍스트＞') ||
                    innerHTML.includes('&lt;출처 검증 텍스트&gt;')) && 
                   (textContent.includes('지니 계수는 소득의 불평등 정도를 나타내는') || 
                    innerHTML.includes('지니 계수는 소득의 불평등 정도를 나타내는'))) {
            console.log('🗑️ 문항 8번 중복된 h6 엘리먼트 제거:', element);
            element.remove();
          }
        });
      } catch (error) {
        console.error('중복 엘리먼트 제거 중 오류:', error);
      }
    };

    // 컴포넌트 렌더링 후 약간의 지연을 두고 실행
    const timeoutId = setTimeout(removeDuplicateElements, 500);
    
    return () => clearTimeout(timeoutId);
  }, [currentQuestionIndex, individualQuestions]);

  // 개별 문항 가져오기
  const fetchIndividualQuestions = async () => {
    try {
      setLoadingQuestions(true);
      const response = await fetch(`${API_URL}/api/assessment/individual-questions`);
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }
      const data = await response.json();
      setIndividualQuestions(data);
      console.log(`🔍 개별 문항 ${data.length}개 로드 완료`);
      
      // 디버깅: 각 문항의 유형과 데이터 확인
      data.forEach((question, index) => {
        console.log(`📋 문항 ${index + 1}:`, {
          id: question.id,
          title: question.title,
          type: question.question_type,
          stem_length: question.stem?.length || 0,
          stem_preview: question.stem ? question.stem.substring(0, 100) + (question.stem.length > 100 ? '...' : '') : 'null',
          options_type: typeof question.options,
          options_count: Array.isArray(question.options) ? question.options.length : 0,
          ox_statements: question.ox_statements?.length || 0,
          ox_statements_data: question.ox_statements,
          ox_answers: question.ox_answers?.length || 0,
          ox_answers_data: question.ox_answers,
          drag_items: question.drag_items?.length || 0,
          drop_targets: question.drop_targets?.length || 0
        });
        
        // 🔍 AI 응답 데이터 상세 분석
        if (question.ai_response) {
          console.log(`🤖 문항 ${question.id} AI 응답 분석:`, {
            ai_response_type: typeof question.ai_response,
            ai_response_length: question.ai_response.length,
            contains_brackets: question.ai_response.includes('<') && question.ai_response.includes('>'),
            contains_html_tags: /<[a-zA-Z][^>]*>/g.test(question.ai_response),
            html_tag_matches: question.ai_response.match(/<[a-zA-Z][^>]*>/g) || [],
            ai_response_preview: question.ai_response.substring(0, 200) + (question.ai_response.length > 200 ? '...' : '')
          });
        }
        
        // 서술형 문항인 경우 상세 디버깅
        if (question.question_type === 'essay' || question.question_type === 'constructed_response') {
          console.log(`✍️ 서술형 문항 상세 분석 (${question.id}):`, {
            question_type: question.question_type,
            stem: question.stem,
            options: question.options,
            has_material: !!question.material
          });
        }
        
        // HTML 포함 문항인 경우 상세 디버깅
        if (question.stem && typeof question.stem === 'string' && (question.stem.includes('<') || question.stem.includes('>'))) {
          console.log(`🌐 HTML 포함 문항 상세 분석 (${question.id}):`, {
            question_type: question.question_type,
            stem_length: question.stem.length,
            has_html_tags: /<[^>]*>/g.test(question.stem),
            html_tag_count: (question.stem.match(/<[^>]*>/g) || []).length,
            stem_preview: question.stem.substring(0, 200)
          });
        }
        
        // OX형 문항인 경우 상세 디버깅
        if (question.question_type === 'ox_check') {
          console.log(`🔍 OX형 문항 상세 분석 (${question.id}):`, {
            ox_statements_type: typeof question.ox_statements,
            ox_statements_isArray: Array.isArray(question.ox_statements),
            ox_statements_content: question.ox_statements,
            ox_answers_type: typeof question.ox_answers,
            ox_answers_isArray: Array.isArray(question.ox_answers),
            ox_answers_content: question.ox_answers
          });
        }
      });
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
      
      // 문항 유형별 답변 데이터 처리
      if (currentQuestion.question_type === 'sentence_highlight' && Array.isArray(value)) {
        answerData = {
          highlight_indices: value,
          answer_type: "sentence_highlight",
          user_answer: value.sort((a, b) => a - b).join(',')
        };
      } else if (currentQuestion.question_type === 'drag_drop' && typeof value === 'object') {
        // 드래그 앤 드롭 답변 처리
        answerData = {
          item_mapping: value,
          answer_type: "drag_drop",
          user_answer: JSON.stringify(value)
        };
      } else if (currentQuestion.question_type === 'ox_check' && typeof value === 'object') {
        // OX 체크 답변 처리
        answerData = {
          ox_selections: value,
          answer_type: "ox_check",
          user_answer: JSON.stringify(value)
        };
      } else {
        // 기본 답변 처리 (MCQ, essay 등)
        answerData = { user_answer: value };
      }
      
      console.log(`답변 저장 시도 - 문항 유형: ${currentQuestion.question_type}, 답변:`, answerData);
      
      // 원본 문항 ID를 사용하여 답변 저장
      const originalQuestionId = currentQuestion.original_id || currentQuestion.id;
      const saveResponse = await fetch(`${API_URL}/api/assessment/answer/${originalQuestionId}`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(answerData)
      });
      
      if (!saveResponse.ok) {
        throw new Error('답변 저장 실패');
      }
      
      console.log('답변 저장 성공');
      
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
      const response = await fetch(`${API_URL}/api/assessment/submit`, {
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
    
    console.log(`문항 렌더링 - 유형: ${currentQuestion.question_type}, ID: ${currentQuestion.id}`);
    
    // 🔍 문항 타입별 상세 디버깅
    console.log(`🔍 문항 ${currentQuestion.id} 상세 정보:`, {
      question_type: currentQuestion.question_type,
      has_options: Array.isArray(currentQuestion.options) && currentQuestion.options.length > 0,
      options_count: Array.isArray(currentQuestion.options) ? currentQuestion.options.length : 0,
      stem_length: currentQuestion.stem?.length || 0,
      stem_preview: currentQuestion.stem ? currentQuestion.stem.substring(0, 100) : 'null'
    });
    
    switch (currentQuestion.question_type) {
      case 'drag_drop':
        console.log('드래그앤드롭 문항 렌더링:', {
          question_id: currentQuestion.id,
          drag_items: currentQuestion.drag_items,
          drop_targets: currentQuestion.drop_targets,
          drag_drop_mapping: currentQuestion.drag_drop_mapping,
          drag_items_length: currentQuestion.drag_items?.length || 0,
          drop_targets_length: currentQuestion.drop_targets?.length || 0
        });
        
        if (!currentQuestion.drag_items || currentQuestion.drag_items.length === 0 || 
            !currentQuestion.drop_targets || currentQuestion.drop_targets.length === 0) {
          return (
            <Alert severity="warning" sx={{ mb: 2 }}>
              <AlertTitle>드래그앤드롭 문항 데이터 부족</AlertTitle>
              이 문항에 드래그 아이템 또는 드롭 타겟이 설정되지 않았습니다.
              <details style={{ marginTop: '8px' }}>
                <summary>디버깅 정보</summary>
                <pre style={{ fontSize: '0.75rem', marginTop: '8px' }}>
                  {JSON.stringify({
                    question_id: currentQuestion.id,
                    question_type: currentQuestion.question_type,
                    title: currentQuestion.title,
                    drag_items: currentQuestion.drag_items,
                    drop_targets: currentQuestion.drop_targets,
                    drag_drop_mapping: currentQuestion.drag_drop_mapping
                  }, null, 2)}
                </pre>
              </details>
            </Alert>
          );
        }
        
        return (
          <Box>
            {/* 🔵 Blue Box */}
            <Box sx={{ p: 2, border: '1px solid', borderColor: 'primary.light', borderRadius: 1, mb: 2, backgroundColor: 'primary.lighter' }}>
              <Typography variant="h6" gutterBottom>문항</Typography>
              <SafeHTMLRenderer content={safeString(currentQuestion.stem)} />
            </Box>
            {/* 🟡 Yellow Box */}
            <Box>
              <DragDrop
                question={currentQuestion}
                onAnswerChange={handleAnswerChange}
                currentAnswer={currentAnswer}
              />
            </Box>
          </Box>
        );
      case 'ox_check':
        console.log('OX 체크 문항 렌더링:', {
          question_id: currentQuestion.id,
          ox_statements: currentQuestion.ox_statements,
          ox_statements_type: typeof currentQuestion.ox_statements,
          ox_statements_isArray: Array.isArray(currentQuestion.ox_statements),
          ox_answers: currentQuestion.ox_answers,
          ox_answers_type: typeof currentQuestion.ox_answers,
          ox_answers_isArray: Array.isArray(currentQuestion.ox_answers),
          ox_statements_length: currentQuestion.ox_statements?.length || 0
        });
        
        // OX 진술문 데이터 검증 및 정규화
        let normalizedStatements = [];
        if (Array.isArray(currentQuestion.ox_statements)) {
          normalizedStatements = currentQuestion.ox_statements;
        } else if (currentQuestion.ox_statements && typeof currentQuestion.ox_statements === 'string') {
          try {
            normalizedStatements = JSON.parse(currentQuestion.ox_statements);
          } catch (e) {
            console.error('OX statements JSON 파싱 오류:', e);
            normalizedStatements = [];
          }
        }
        
        console.log('정규화된 OX 진술문:', normalizedStatements);
        
        if (!normalizedStatements || normalizedStatements.length === 0) {
          return (
            <Alert severity="warning" sx={{ mb: 2 }}>
              <AlertTitle>OX 체크 문항 데이터 부족</AlertTitle>
              이 문항에 OX 진술문이 설정되지 않았습니다.
              <details style={{ marginTop: '8px' }}>
                <summary>디버깅 정보</summary>
                <pre style={{ fontSize: '0.75rem', marginTop: '8px' }}>
                  {JSON.stringify({
                    question_id: currentQuestion.id,
                    question_type: currentQuestion.question_type,
                    title: currentQuestion.title,
                    ox_statements_raw: currentQuestion.ox_statements,
                    ox_statements_normalized: normalizedStatements,
                    ox_answers: currentQuestion.ox_answers
                  }, null, 2)}
                </pre>
              </details>
            </Alert>
          );
        }
        
        return (
          <Box>
            {/* 🔵 Blue Box */}
            <Box sx={{ p: 2, border: '1px solid', borderColor: 'primary.light', borderRadius: 1, mb: 2, backgroundColor: 'primary.lighter' }}>
              <Typography variant="h6" gutterBottom>문항</Typography>
              <SafeHTMLRenderer content={safeString(currentQuestion.stem)} />
            </Box>
            {/* 🟡 Yellow Box */}
            <Box>
              <OXCheck
                question={{
                  ...currentQuestion,
                  ox_statements: normalizedStatements,
                }}
                onChange={handleAnswerChange}
                userAnswer={currentAnswer || {}}
              />
            </Box>
          </Box>
        );
      case 'sentence_highlight':
        return (
          <Box>
            {/* 🔵 Blue Box */}
            <Box sx={{ p: 2, border: '1px solid', borderColor: 'primary.light', borderRadius: 1, mb: 2, backgroundColor: 'primary.lighter' }}>
              <Typography variant="h6" gutterBottom>문항</Typography>
              {currentQuestion.stem && <SafeHTMLRenderer content={safeString(currentQuestion.stem)} sx={{ mb: 1 }}/>}
              {currentQuestion.highlight_instruction && 
                <Alert severity="info" sx={{ mt: 1 }}>{safeString(currentQuestion.highlight_instruction)}</Alert>
              }
            </Box>
            {/* 🟡 Yellow Box */}
            <Box>
              <SentenceHighlight
                questionData={currentQuestion}
                onAnswerChange={handleAnswerChange}
                currentAnswer={currentAnswer}
              />
            </Box>
          </Box>
        );
      case 'essay':
      case 'constructed_response':
        console.log(`✍️ 서술형 문항 렌더링 (ID: ${currentQuestion.id})`);
        return (
          <Box>
            <Typography variant="h6" gutterBottom>문항</Typography>
            <SafeHTMLRenderer content={currentQuestion.stem} />
            <TextField
              fullWidth
              multiline
              rows={4}
              variant="outlined"
              placeholder="여기에 답안을 작성하세요."
              value={answers[currentQuestion.id]?.content || ''}
              onChange={(e) => handleAnswerChange(currentQuestion.id, e.target.value)}
              sx={{ mt: 2, backgroundColor: 'background.paper' }}
            />
          </Box>
        );
      case 'mcq':
        // 선다형 문항 처리 (명시적 mcq 타입)
        console.log(`🔘 선다형 문항 렌더링 중 (${currentQuestion.id}):`, {
          question_type: currentQuestion.question_type,
          options_count: Array.isArray(currentQuestion.options) ? currentQuestion.options.length : 0,
          options: currentQuestion.options
        });
        
        if (Array.isArray(currentQuestion.options) && currentQuestion.options.length > 0) {
          return (
            <Box>
              {/* 🔵 Blue Box */}
              <Box sx={{ p: 2, border: '1px solid', borderColor: 'primary.light', borderRadius: 1, mb: 2, backgroundColor: 'primary.lighter' }}>
                <Typography variant="h6" gutterBottom>문항</Typography>
                <SafeHTMLRenderer content={safeString(currentQuestion.stem)} />
              </Box>

              {/* 🟢 Green Box */}
              {currentQuestion.material && (
                <Box sx={{ p: 2, border: '1px solid', borderColor: 'grey.300', borderRadius: 1, mb: 2 }}>
                  <Typography variant="subtitle1" gutterBottom>자료</Typography>
                  <SafeHTMLRenderer content={safeString(currentQuestion.material)} />
                </Box>
              )}

              {/* 🟡 Yellow Box */}
              <Box>
                {currentQuestion.options.map((option, index) => (
                  <Button
                    key={index}
                    variant={currentAnswer === option ? "contained" : "outlined"}
                    onClick={() => handleAnswerChange(option)}
                    sx={{ display: 'block', mb: 1, textAlign: 'left' }}
                    fullWidth
                  >
                    <SafeHTMLRenderer content={safeString(option)} />
                  </Button>
                ))}
              </Box>
            </Box>
          );
        } else {
          return (
            <Box>
              {/* 🔵 Blue Box */}
              <Box sx={{ p: 2, border: '1px solid', borderColor: 'primary.light', borderRadius: 1, mb: 2, backgroundColor: 'primary.lighter' }}>
                <Typography variant="h6" gutterBottom>문항</Typography>
                <SafeHTMLRenderer content={safeString(currentQuestion.stem)} />
              </Box>
              <Alert severity="warning">선택지가 없습니다. 관리자에게 문의하세요.</Alert>
            </Box>
          );
        }
      default:
        // 알 수 없는 문항 타입에 대한 기본 처리
        console.log(`❓ 알 수 없는 문항 타입 (${currentQuestion.id}):`, {
          question_type: currentQuestion.question_type,
          has_options: Array.isArray(currentQuestion.options) && currentQuestion.options.length > 0,
          options_count: Array.isArray(currentQuestion.options) ? currentQuestion.options.length : 0
        });
        
        // 옵션이 있으면 선다형으로, 없으면 서술형으로 처리
        if (Array.isArray(currentQuestion.options) && currentQuestion.options.length > 0) {
          console.log(`⚠️ 알 수 없는 타입이지만 옵션이 있어 선다형으로 처리: ${currentQuestion.question_type}`);
          return (
            <Box>
              {/* 🔵 Blue Box */}
              <Box sx={{ p: 2, border: '1px solid', borderColor: 'primary.light', borderRadius: 1, mb: 2, backgroundColor: 'primary.lighter' }}>
                <Typography variant="h6" gutterBottom>문항</Typography>
                <SafeHTMLRenderer content={safeString(currentQuestion.stem)} />
              </Box>

              {/* 🟢 Green Box */}
              {currentQuestion.material && (
                <Box sx={{ p: 2, border: '1px solid', borderColor: 'grey.300', borderRadius: 1, mb: 2 }}>
                  <Typography variant="subtitle1" gutterBottom>자료</Typography>
                  <SafeHTMLRenderer content={safeString(currentQuestion.material)} />
                </Box>
              )}

              {/* 🟡 Yellow Box */}
              <Box>
                {currentQuestion.options.map((option, index) => (
                  <Button
                    key={index}
                    variant={currentAnswer === option ? "contained" : "outlined"}
                    onClick={() => handleAnswerChange(option)}
                    sx={{ display: 'block', mb: 1, textAlign: 'left' }}
                    fullWidth
                  >
                    <SafeHTMLRenderer content={safeString(option)} />
                  </Button>
                ))}
              </Box>
            </Box>
                     );
         } else {
           console.log(`✍️ 알 수 없는 타입이지만 옵션이 없어 서술형으로 처리: ${currentQuestion.question_type}`);
           return (
             <Box>
               {/* 🔵 Blue Box */}
               <Box sx={{ p: 2, border: '1px solid', borderColor: 'primary.light', borderRadius: 1, mb: 2, backgroundColor: 'primary.lighter' }}>
                 <Typography variant="h6" gutterBottom>문항</Typography>
                 <SafeHTMLRenderer content={safeString(currentQuestion.stem)} />
               </Box>

               {/* 🟢 Green Box */}
               {currentQuestion.material && (
                 <Box sx={{ p: 2, border: '1px solid', borderColor: 'grey.300', borderRadius: 1, mb: 2 }}>
                   <Typography variant="subtitle1" gutterBottom>자료</Typography>
                   <SafeHTMLRenderer content={safeString(currentQuestion.material)} />
                 </Box>
               )}

               {/* 🟡 Yellow Box - 서술형 답변 입력란 */}
               <Box>
                 <TextField
                   label="답변을 입력하세요"
                   multiline
                   rows={6}
                   fullWidth
                   variant="outlined"
                   value={currentAnswer || ''}
                   onChange={(e) => handleAnswerChange(e.target.value)}
                   placeholder="여기에 답변을 작성해주세요..."
                   sx={{ 
                     mb: 2,
                     '& .MuiOutlinedInput-root': {
                       backgroundColor: 'background.paper'
                     }
                   }}
                 />
                 <Typography variant="body2" color="text.secondary">
                   충분한 내용으로 답변을 작성해주세요. 답변은 자동으로 저장됩니다.
                 </Typography>
               </Box>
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
        {/* 🔴 좌측 텍스트 영역 */}
        <Paper sx={{ flex: 1, p: 3, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
          {/* 고정 요소: 제목 */}
          <Typography variant="h5" gutterBottom sx={{ flexShrink: 0 }}>
            {safeString(currentQuestion.title)}
          </Typography>
          
          <Box sx={{ mt: 2, display: 'flex', flexDirection: 'column', flex: 1, minHeight: 0 }}>
            {/* 고정 요소: 탭 */}
            <Tabs 
              value={activeSourceTab} 
              onChange={(e, newValue) => setActiveSourceTab(newValue)}
              variant="scrollable"
              scrollButtons="auto"
              sx={{ flexShrink: 0, borderBottom: 1, borderColor: 'divider' }}
            >
              <Tab label="인공지능 답변" />
              {currentQuestion.sources && Array.isArray(currentQuestion.sources) && 
               currentQuestion.sources.map((source, index) => (
                <Tab key={index} label={`출처 ${index + 1}`} />
              ))}
            </Tabs>
            
            {/* 스크롤 영역: 텍스트 본문 */}
            <Box sx={{ pt: 2, flex: 1, overflow: 'auto' }}>
              {activeSourceTab === 0 ? (
                <SafeHTMLRenderer 
                  content={safeString(currentQuestion.ai_response) || "AI 응답을 불러오는 중..."}
                  variant="body1"
                />
              ) : (
                <SafeHTMLRenderer 
                  content={currentQuestion.sources && currentQuestion.sources[activeSourceTab - 1] ? 
                    safeString(currentQuestion.sources[activeSourceTab - 1].content) : 
                    "출처 내용을 불러오는 중..."}
                  variant="body1"
                />
              )}
            </Box>
          </Box>
        </Paper>

        {/* 우측 문항 영역 */}
        <Paper sx={{ flex: 1, p: 3, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
          {/* 고정 요소: 헤더 */}
          <Box sx={{ flexShrink: 0 }}>
            <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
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
              sx={{ mb: 2 }}
            />
            {!isOnline && (
              <Alert severity="warning" sx={{ mb: 2 }}>
                오프라인 모드입니다. 답변은 로컬에 저장되며 온라인 연결 시 동기화됩니다.
              </Alert>
            )}
          </Box>

          {/* 스크롤 영역: 문항 내용 전체 */}
          <Box sx={{ flex: 1, overflow: 'auto', pr: 1 }}>
            {renderQuestionByType()}
          </Box>

          {/* 고정 요소: 버튼 */}
          <Box sx={{ display: 'flex', justifyContent: 'space-between', pt: 2, flexShrink: 0, borderTop: 1, borderColor: 'divider' }}>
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