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
  FormControlLabel
} from '@mui/material';

// OX 체크형 문항 컴포넌트
const OXCheck = ({ question, userAnswer, onChange }) => {
  // 진술문 목록
  const [statements, setStatements] = useState([]);
  // 사용자 선택 (각 진술문별 O/X 선택)
  const [selections, setSelections] = useState({});

  // 초기 데이터 설정
  useEffect(() => {
    if (question && question.ox_statements) {
      setStatements(question.ox_statements || []);
    }

    // 저장된 사용자 답변이 있으면 복원
    if (userAnswer) {
      try {
        const parsedAnswer = typeof userAnswer === 'string' 
          ? JSON.parse(userAnswer) 
          : userAnswer;
        setSelections(parsedAnswer);
      } catch (e) {
        console.error('답변 파싱 오류:', e);
        setSelections({});
      }
    } else {
      // 초기화: 각 진술문에 대해 기본값 null (선택 안함)
      const initialSelections = {};
      if (question && question.ox_statements) {
        question.ox_statements.forEach(statement => {
          initialSelections[statement.id] = null;
        });
      }
      setSelections(initialSelections);
    }
  }, [question, userAnswer]);

  // 사용자 선택 변경 핸들러
  const handleSelectionChange = (statementId, isO) => {
    const newSelections = {
      ...selections,
      [statementId]: isO
    };
    
    setSelections(newSelections);
    
    // 상위 컴포넌트에 변경 알림
    if (onChange) {
      onChange(newSelections);
    }
  };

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
            {statements.map((statement) => (
              <TableRow key={statement.id}>
                <TableCell>
                  <Typography>{statement.content}</Typography>
                </TableCell>
                <TableCell align="center">
                  <Radio
                    checked={selections[statement.id] === true}
                    onChange={() => handleSelectionChange(statement.id, true)}
                    value="O"
                    name={`radio-${statement.id}`}
                  />
                </TableCell>
                <TableCell align="center">
                  <Radio
                    checked={selections[statement.id] === false}
                    onChange={() => handleSelectionChange(statement.id, false)}
                    value="X"
                    name={`radio-${statement.id}`}
                  />
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {/* 선택 안내 문구 */}
      {statements.length > 0 && (
        <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
          각 문장에 대해 O 또는 X를 선택하세요.
        </Typography>
      )}
    </Box>
  );
};

export default OXCheck; 