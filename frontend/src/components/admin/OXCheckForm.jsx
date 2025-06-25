import React, { useState, useEffect } from 'react';
import { 
  Box, 
  TextField, 
  Typography, 
  Paper, 
  Button,
  IconButton,
  Divider,
  Grid,
  Radio,
  RadioGroup,
  FormControlLabel,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  FormControl
} from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import AddIcon from '@mui/icons-material/Add';

/**
 * OXCheckForm component for administrators to create and edit
 * OX check type questions
 * 
 * @param {Object} props
 * @param {Object} props.questionData - Existing question data (if editing)
 * @param {Function} props.onChange - Callback when form data changes
 */
const OXCheckForm = ({ questionData, onChange }) => {
  // State for form fields
  const [formData, setFormData] = useState({
    ox_statements: [],
    ox_answers: []
  });

  // Initialize form with existing data
  useEffect(() => {
    if (questionData) {
      const initialData = {
        ox_statements: questionData.ox_statements || [],
        ox_answers: questionData.ox_answers || []
      };
      
      setFormData(initialData);
    }
  }, [questionData]);

  // Add a new statement
  const addStatement = () => {
    const newStatement = {
      id: `statement_${Date.now()}`,
      content: ''
    };
    
    const updatedStatements = [...formData.ox_statements, newStatement];
    
    // Also add a corresponding answer with default null (not selected)
    const newAnswer = {
      statement_id: newStatement.id,
      is_true: null
    };
    
    const updatedAnswers = [...formData.ox_answers, newAnswer];
    
    const updatedData = { 
      ...formData, 
      ox_statements: updatedStatements,
      ox_answers: updatedAnswers
    };
    
    setFormData(updatedData);
    onChange(updatedData);
  };

  // Update statement content
  const updateStatementContent = (index, content) => {
    const updatedStatements = [...formData.ox_statements];
    updatedStatements[index].content = content;
    
    const updatedData = { ...formData, ox_statements: updatedStatements };
    setFormData(updatedData);
    onChange(updatedData);
  };

  // Delete a statement
  const deleteStatement = (index) => {
    const statementId = formData.ox_statements[index].id;
    
    // Remove the statement
    const updatedStatements = formData.ox_statements.filter((_, i) => i !== index);
    
    // Also remove corresponding answer
    const updatedAnswers = formData.ox_answers.filter(
      answer => answer.statement_id !== statementId
    );
    
    const updatedData = { 
      ...formData, 
      ox_statements: updatedStatements,
      ox_answers: updatedAnswers
    };
    
    setFormData(updatedData);
    onChange(updatedData);
  };

  // Update answer (O or X)
  const updateAnswer = (statementId, isTrue) => {
    const updatedAnswers = [...formData.ox_answers];
    
    // Find the index of the answer for this statement
    const answerIndex = updatedAnswers.findIndex(
      answer => answer.statement_id === statementId
    );
    
    if (answerIndex >= 0) {
      // Update existing answer
      updatedAnswers[answerIndex].is_true = isTrue;
    } else {
      // Create a new answer if not found
      updatedAnswers.push({
        statement_id: statementId,
        is_true: isTrue
      });
    }
    
    const updatedData = { ...formData, ox_answers: updatedAnswers };
    setFormData(updatedData);
    onChange(updatedData);
  };

  // Find the answer for a statement
  const getAnswerForStatement = (statementId) => {
    const answer = formData.ox_answers.find(
      a => a.statement_id === statementId
    );
    
    if (!answer) {
      return null;
    }
    
    return answer.is_true;
  };

  return (
    <Box sx={{ mt: 3 }}>
      <Typography variant="h6" gutterBottom>
        OX 체크 문항 설정
      </Typography>
      
      <Paper elevation={0} variant="outlined" sx={{ p: 2, mb: 3 }}>
        <Typography variant="subtitle1" gutterBottom>
          OX 진술문 및 정답 설정
        </Typography>
        <Divider sx={{ mb: 2 }} />
        
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell width="70%">진술문</TableCell>
                <TableCell align="center" width="10%">O</TableCell>
                <TableCell align="center" width="10%">X</TableCell>
                <TableCell align="center" width="10%">삭제</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {formData.ox_statements.map((statement, index) => (
                <TableRow key={statement.id}>
                  <TableCell>
                    <TextField
                      fullWidth
                      value={statement.content}
                      onChange={(e) => updateStatementContent(index, e.target.value)}
                      placeholder={`진술문 ${index + 1}`}
                      size="small"
                    />
                  </TableCell>
                  <TableCell align="center">
                    <Radio
                      checked={getAnswerForStatement(statement.id) === true}
                      onChange={() => updateAnswer(statement.id, true)}
                      value="O"
                      name={`radio-${statement.id}`}
                    />
                  </TableCell>
                  <TableCell align="center">
                    <Radio
                      checked={getAnswerForStatement(statement.id) === false}
                      onChange={() => updateAnswer(statement.id, false)}
                      value="X"
                      name={`radio-${statement.id}`}
                    />
                  </TableCell>
                  <TableCell align="center">
                    <IconButton 
                      color="error" 
                      onClick={() => deleteStatement(index)}
                      size="small"
                    >
                      <DeleteIcon />
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
        
        <Button
          startIcon={<AddIcon />}
          variant="outlined"
          onClick={addStatement}
          sx={{ mt: 2 }}
        >
          진술문 추가
        </Button>
      </Paper>
      
      {/* Preview Section */}
      {formData.ox_statements.length > 0 && (
        <Paper elevation={0} variant="outlined" sx={{ p: 2 }}>
          <Typography variant="subtitle1" gutterBottom>
            정답 미리보기
          </Typography>
          <Divider sx={{ mb: 2 }} />
          
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>진술문</TableCell>
                  <TableCell align="center" width="20%">정답</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {formData.ox_statements.map((statement) => (
                  <TableRow key={statement.id}>
                    <TableCell>{statement.content}</TableCell>
                    <TableCell align="center">
                      {getAnswerForStatement(statement.id) === true ? 'O' :
                       getAnswerForStatement(statement.id) === false ? 'X' : 
                       '(미설정)'}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </TableContainer>
        </Paper>
      )}
    </Box>
  );
};

export default OXCheckForm; 