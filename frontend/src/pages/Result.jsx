import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAssessment } from '../contexts/AssessmentContext';
import {
  Box,
  Container,
  Paper,
  Typography,
  Button,
  Divider,
  List,
  ListItem,
  ListItemText,
  Chip,
  Alert,
  CircularProgress
} from '@mui/material';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import CancelIcon from '@mui/icons-material/Cancel';
import HomeIcon from '@mui/icons-material/Home';

const Result = () => {
  const { result, loading, error, resetAssessment } = useAssessment();
  const navigate = useNavigate();

  const handleReturnHome = () => {
    resetAssessment();
    navigate('/');
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return (
      <Container maxWidth="md" sx={{ mt: 4 }}>
        <Alert severity="error">{error}</Alert>
        <Button
          variant="contained"
          startIcon={<HomeIcon />}
          onClick={handleReturnHome}
          sx={{ mt: 2 }}
        >
          처음으로 돌아가기
        </Button>
      </Container>
    );
  }

  if (!result) {
    navigate('/assessment');
    return null;
  }

  const scorePercentage = (result.total_score / result.max_score) * 100;

  return (
    <Container maxWidth="md" sx={{ mt: 4, mb: 8 }}>
      <Paper elevation={3} sx={{ p: 4 }}>
        <Typography variant="h4" align="center" gutterBottom>
          평가 결과
        </Typography>

        <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', my: 4 }}>
          <Box
            sx={{
              position: 'relative',
              display: 'inline-flex',
              width: 200,
              height: 200,
            }}
          >
            <CircularProgress
              variant="determinate"
              value={scorePercentage}
              size={200}
              thickness={5}
              sx={{ color: scorePercentage >= 70 ? 'success.main' : 'warning.main' }}
            />
            <Box
              sx={{
                top: 0,
                left: 0,
                bottom: 0,
                right: 0,
                position: 'absolute',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                flexDirection: 'column',
              }}
            >
              <Typography variant="h4" component="div" color="text.primary">
                {Math.round(scorePercentage)}%
              </Typography>
              <Typography variant="body2" color="text.secondary">
                {result.total_score.toFixed(1)} / {result.max_score.toFixed(1)}
              </Typography>
            </Box>
          </Box>
        </Box>

        <Typography variant="h6" gutterBottom>
          피드백
        </Typography>
        <Typography variant="body1" paragraph sx={{ whiteSpace: 'pre-line' }}>
          {result.feedback}
        </Typography>

        <Divider sx={{ my: 3 }} />

        <Typography variant="h6" gutterBottom>
          문항별 결과
        </Typography>
        <List>
          {result.question_results.map((qResult, index) => (
            <Paper key={qResult.question_id} elevation={1} sx={{ mb: 2, p: 2 }}>
              <ListItem alignItems="flex-start" sx={{ px: 0 }}>
                <ListItemText
                  primary={
                    <Box sx={{ display: 'flex', alignItems: 'center' }}>
                      <Typography variant="subtitle1" component="span">
                        문항 {index + 1}
                      </Typography>
                      {qResult.is_correct ? (
                        <Chip
                          icon={<CheckCircleIcon />}
                          label="정답"
                          color="success"
                          size="small"
                          sx={{ ml: 1 }}
                        />
                      ) : (
                        <Chip
                          icon={<CancelIcon />}
                          label="오답"
                          color="error"
                          size="small"
                          sx={{ ml: 1 }}
                        />
                      )}
                      <Typography variant="body2" color="text.secondary" sx={{ ml: 'auto' }}>
                        점수: {qResult.score.toFixed(1)}
                      </Typography>
                    </Box>
                  }
                  secondary={
                    <>
                      <Typography variant="body2" color="text.primary" sx={{ mt: 1 }}>
                        정답: {qResult.correct_answer}
                      </Typography>
                      {qResult.explanation && (
                        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                          해설: {qResult.explanation}
                        </Typography>
                      )}
                    </>
                  }
                />
              </ListItem>
            </Paper>
          ))}
        </List>

        <Box sx={{ mt: 4, textAlign: 'center' }}>
          <Button
            variant="contained"
            size="large"
            startIcon={<HomeIcon />}
            onClick={handleReturnHome}
          >
            처음으로 돌아가기
          </Button>
        </Box>
      </Paper>
    </Container>
  );
};

export default Result; 