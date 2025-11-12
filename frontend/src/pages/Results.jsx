import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Typography,
  Card,
  CardContent,
  Button,
  Box,
  Divider,
  Chip,
  LinearProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Grid,
  Alert,
  CircularProgress
} from '@mui/material';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import CancelIcon from '@mui/icons-material/Cancel';
import HomeIcon from '@mui/icons-material/Home';

const Results = () => {
  const navigate = useNavigate();
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchResults();
  }, []);

  const fetchResults = async () => {
    try {
      console.log('📊 평가 결과 조회 시작...');
      const response = await fetch('/api/assessment/results');
      
      if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
      }
      
      const data = await response.json();
      console.log('📊 평가 결과 수신:', data);
      
      setResults(data);
    } catch (error) {
      console.error('❌ 평가 결과 조회 실패:', error);
      setError(error.message);
    } finally {
      setLoading(false);
    }
  };

  const formatUserAnswer = (answer, questionType) => {
    if (!answer) return '답변 없음';
    
    try {
      // JSON 문자열인 경우 파싱 시도
      if (typeof answer === 'string' && (answer.startsWith('{') || answer.startsWith('['))) {
        const parsed = JSON.parse(answer);
        
        if (questionType === 'ox_check' && parsed.ox_answers) {
          return Object.entries(parsed.ox_answers)
            .map(([key, value]) => `${key}: ${value ? 'O' : 'X'}`)
            .join(', ');
        }
        
        if (questionType === 'drag_drop' && parsed.mappings) {
          return Object.entries(parsed.mappings)
            .map(([key, value]) => `${key} → ${value}`)
            .join(', ');
        }
        
        if (questionType === 'sentence_highlight' && parsed.highlight_indices) {
          return `문장 ${parsed.highlight_indices.join(', ')}번 선택`;
        }
        
        return JSON.stringify(parsed, null, 2);
      }
      
      return answer.toString();
    } catch (e) {
      return answer.toString();
    }
  };

  const getQuestionTypeLabel = (type) => {
    const typeMap = {
      'ox_check': 'OX형',
      'drag_drop': '드래그드롭',
      'sentence_highlight': '문장하이라이트',
      'multiple_choice': '객관식',
      'mcq': '객관식',
      'essay': '서술형'
    };
    return typeMap[type] || type;
  };

  const getAreaName = (questionId) => {
    if (typeof questionId === 'string') {
      const originalId = questionId.split('-')[0];
      switch (originalId) {
        case '10': return '과학';
        case '11': return '사회';
        case '12': return '인문';
        default: return '기타';
      }
    }
    return '기타';
  };

  if (loading) {
    return (
      <Container maxWidth="md" sx={{ mt: 4, textAlign: 'center' }}>
        <CircularProgress size={60} />
        <Typography variant="h6" sx={{ mt: 2 }}>
          평가 결과를 불러오는 중...
        </Typography>
      </Container>
    );
  }

  if (error) {
    return (
      <Container maxWidth="md" sx={{ mt: 4 }}>
        <Alert severity="error" sx={{ mb: 2 }}>
          평가 결과를 불러오는 중 오류가 발생했습니다: {error}
        </Alert>
        <Button
          variant="contained"
          onClick={() => navigate('/')}
          startIcon={<HomeIcon />}
        >
          홈으로 돌아가기
        </Button>
      </Container>
    );
  }

  if (!results) {
    return (
      <Container maxWidth="md" sx={{ mt: 4 }}>
        <Alert severity="warning">
          평가 결과 데이터가 없습니다.
        </Alert>
      </Container>
    );
  }

  const { total_questions, total_correct, percentage, question_results } = results;

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      {/* 전체 결과 요약 */}
      <Card sx={{ mb: 4, background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white' }}>
        <CardContent sx={{ textAlign: 'center', py: 4 }}>
          <Typography variant="h3" component="h1" gutterBottom>
            🎯 평가 결과
          </Typography>
          <Typography variant="h4" sx={{ fontWeight: 'bold', mb: 2 }}>
            {total_correct}/{total_questions}문항 정답 ({percentage}%)
          </Typography>
          <Typography variant="body1" sx={{ opacity: 0.9 }}>
            총 3개 영역 12문항 중 {total_correct}문항을 맞추셨습니다.
          </Typography>
          
          {/* 진행률 바 */}
          <Box sx={{ mt: 3, mx: 4 }}>
            <LinearProgress 
              variant="determinate" 
              value={percentage} 
              sx={{ 
                height: 10, 
                borderRadius: 5,
                backgroundColor: 'rgba(255,255,255,0.3)',
                '& .MuiLinearProgress-bar': {
                  backgroundColor: percentage >= 70 ? '#4caf50' : percentage >= 50 ? '#ff9800' : '#f44336'
                }
              }}
            />
          </Box>
        </CardContent>
      </Card>

      {/* 영역별 요약 */}
      <Card sx={{ mb: 4 }}>
        <CardContent>
          <Typography variant="h6" gutterBottom>
            📊 영역별 상세 결과
          </Typography>
          <Grid container spacing={2}>
            {['과학', '인문', '사회'].map((area) => {
              const areaQuestions = question_results.filter(q => getAreaName(q.question_id) === area);
              const areaCorrect = areaQuestions.filter(q => q.is_correct).length;
              const areaTotal = areaQuestions.length;
              const areaPercentage = Math.round((areaCorrect / areaTotal) * 100);
              
              return (
                <Grid item xs={12} sm={4} key={area}>
                  <Card variant="outlined">
                    <CardContent sx={{ textAlign: 'center' }}>
                      <Typography variant="h6" color="primary">
                        {area} 영역
                      </Typography>
                      <Typography variant="h4" sx={{ fontWeight: 'bold', my: 1 }}>
                        {areaCorrect}/{areaTotal}
                      </Typography>
                      <Chip 
                        label={`${areaPercentage}%`} 
                        color={areaPercentage >= 70 ? 'success' : areaPercentage >= 50 ? 'warning' : 'error'} 
                        size="small"
                      />
                    </CardContent>
                  </Card>
                </Grid>
              );
            })}
          </Grid>
        </CardContent>
      </Card>

      {/* 문항별 상세 결과 */}
      <Typography variant="h5" gutterBottom sx={{ mb: 3 }}>
        📝 문항별 상세 결과
      </Typography>

      {question_results.map((result, index) => (
        <Accordion key={result.question_id} sx={{ mb: 2 }}>
          <AccordionSummary expandIcon={<ExpandMoreIcon />}>
            <Box sx={{ display: 'flex', alignItems: 'center', width: '100%' }}>
              {result.is_correct ? (
                <CheckCircleIcon color="success" sx={{ mr: 2 }} />
              ) : (
                <CancelIcon color="error" sx={{ mr: 2 }} />
              )}
              <Box sx={{ flexGrow: 1 }}>
                <Typography variant="h6">
                  문항 {result.question_id} ({getAreaName(result.question_id)} 영역)
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  {getQuestionTypeLabel(result.question_type)} | {result.is_correct ? '정답' : '오답'}
                </Typography>
              </Box>
              <Chip 
                label={result.is_correct ? '정답' : '오답'} 
                color={result.is_correct ? 'success' : 'error'} 
                size="small"
              />
            </Box>
          </AccordionSummary>
          <AccordionDetails>
            <Box>
              {/* 문항 내용 */}
              <Typography variant="h6" gutterBottom color="primary">
                문제:
              </Typography>
              <Typography 
                variant="body1" 
                sx={{ 
                  mb: 3, 
                  p: 2, 
                  backgroundColor: '#f5f5f5', 
                  borderRadius: 1,
                  whiteSpace: 'pre-wrap'
                }}
              >
                {result.question_stem || '문항 내용 없음'}
              </Typography>

              <Divider sx={{ my: 2 }} />

              {/* 답변 비교 */}
              <Grid container spacing={3}>
                <Grid item xs={12} md={6}>
                  <Typography variant="h6" gutterBottom>
                    내 답변:
                  </Typography>
                  <Typography 
                    variant="body1" 
                    sx={{ 
                      p: 2, 
                      backgroundColor: result.is_correct ? '#e8f5e8' : '#ffebee', 
                      borderRadius: 1,
                      whiteSpace: 'pre-wrap'
                    }}
                  >
                    {formatUserAnswer(result.user_answer, result.question_type)}
                  </Typography>
                </Grid>
                <Grid item xs={12} md={6}>
                  <Typography variant="h6" gutterBottom>
                    정답:
                  </Typography>
                  <Typography 
                    variant="body1" 
                    sx={{ 
                      p: 2, 
                      backgroundColor: '#e3f2fd', 
                      borderRadius: 1,
                      whiteSpace: 'pre-wrap'
                    }}
                  >
                    {result.correct_answer}
                  </Typography>
                </Grid>
              </Grid>
            </Box>
          </AccordionDetails>
        </Accordion>
      ))}

      {/* 홈으로 돌아가기 버튼 */}
      <Box sx={{ textAlign: 'center', mt: 4 }}>
        <Button
          variant="contained"
          size="large"
          onClick={() => navigate('/')}
          startIcon={<HomeIcon />}
          sx={{ px: 4, py: 2 }}
        >
          홈으로 돌아가기
        </Button>
      </Box>
    </Container>
  );
};

export default Results; 