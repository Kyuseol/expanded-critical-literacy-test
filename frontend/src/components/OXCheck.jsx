import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Radio,
  RadioGroup,
  FormControlLabel,
  Alert
} from '@mui/material';

// OX 체크형 문항 컴포넌트
const OXCheck = ({ question, onChange, userAnswer }) => {
  // 디버깅 로그 추가
  console.log('OXCheck 컴포넌트 렌더링:', { 
    question: question,
    userAnswer: userAnswer,
    question_type: question?.question_type,
    ox_statements: question?.ox_statements,
    ox_statements_length: question?.ox_statements?.length || 0
  });
  
  // 진술문 목록
  const [statements, setStatements] = useState([]);
  const [answers, setAnswers] = useState({});

  // 초기 데이터 설정
  useEffect(() => {
    console.log('OXCheck useEffect 실행:', { 
      question_type: question?.question_type,
      ox_statements: question?.ox_statements,
      ox_statements_length: question?.ox_statements?.length || 0
    });
    
    if (question && Array.isArray(question.ox_statements)) {
      console.log('OX 진술문 설정:', question.ox_statements);
      setStatements(question.ox_statements);
      
      // 기존 답변이 있으면 복원
      if (userAnswer && typeof userAnswer === 'object') {
        console.log('기존 답변 복원:', userAnswer);
        setAnswers(userAnswer);
      }
    } else {
      console.warn('OX 진술문이 없거나 올바르지 않습니다:', {
        question: question,
        ox_statements: question?.ox_statements,
        is_array: Array.isArray(question?.ox_statements)
      });
      setStatements([]);
    }
  }, [question, userAnswer]);

  // 사용자 선택 변경 핸들러 (statement id 또는 index 기반)
  const handleAnswer = (statementKey, value) => {
    const isTrue = value === 'O';
    const newAnswers = {
      ...answers,
      [statementKey]: isTrue,
    };
    setAnswers(newAnswers);
    onChange(newAnswers);
  };

  if (statements.length === 0) {
    return (
      <Alert severity="error">
        OX 문항의 진술문 데이터가 없습니다. 관리자에게 문의하세요.
      </Alert>
    );
  }

  return (
    <Box sx={{ width: '100%', mt: 2 }}>
      <Typography variant="h6" component="div" gutterBottom>
        {question?.stem || '다음 각 문장에 대해 O 또는 X로 답하세요.'}
      </Typography>

      <TableContainer component={Paper} variant="outlined" sx={{ mt: 2 }}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell width="70%">내용</TableCell>
              <TableCell align="center" width="15%">O</TableCell>
              <TableCell align="center" width="15%">X</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {statements.map((statement, index) => {
              // 객체 형태와 문자열 형태 모두 처리
              const statementText = typeof statement === 'object' && statement.content 
                ? statement.content 
                : typeof statement === 'string' 
                  ? statement 
                  : '진술문 데이터 오류';
              
              const statementKey = typeof statement === 'object' && statement.id 
                ? statement.id 
                : index;
              
              return (
                <TableRow key={statementKey}>
                  <TableCell>
                    <Typography>{statementText}</Typography>
                  </TableCell>
                  <TableCell align="center">
                    <Radio
                      checked={answers[statementKey] === true}
                      onChange={(e) => handleAnswer(statementKey, e.target.value)}
                      value="O"
                      name={`radio-${statementKey}`}
                    />
                  </TableCell>
                  <TableCell align="center">
                    <Radio
                      checked={answers[statementKey] === false}
                      onChange={(e) => handleAnswer(statementKey, e.target.value)}
                      value="X"
                      name={`radio-${statementKey}`}
                    />
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </TableContainer>

      {/* 선택 안내 문구 */}
      {statements.length > 0 ? (
        <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
          각 문장에 대해 O 또는 X를 선택하세요.
        </Typography>
      ) : (
        <Alert severity="warning" sx={{ mt: 2 }}>
          OX 체크 문항의 진술문이 없습니다. 관리자가 문항 설정을 확인해주세요.
          <details style={{ marginTop: '8px' }}>
            <summary>디버깅 정보</summary>
            <pre style={{ fontSize: '0.75rem', marginTop: '8px' }}>
              {JSON.stringify({
                question_type: question?.question_type,
                ox_statements: question?.ox_statements,
                statements_length: statements.length
              }, null, 2)}
            </pre>
          </details>
        </Alert>
      )}
    </Box>
  );
};

export default OXCheck; 