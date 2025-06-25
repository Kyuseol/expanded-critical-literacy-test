import React, { useState, useEffect } from 'react';
import { checkBackendHealth } from '../services/api';
import { Box, Alert, AlertTitle, Button, Collapse, Typography, Paper } from '@mui/material';
import RefreshIcon from '@mui/icons-material/Refresh';

const BackendStatusCheck = () => {
  const [backendStatus, setBackendStatus] = useState({
    isChecking: true,
    isConnected: null,
    message: '백엔드 서버 연결 확인 중...',
    help: null
  });
  const [expanded, setExpanded] = useState(true);
  const [checkCount, setCheckCount] = useState(0);

  useEffect(() => {
    const checkStatus = async () => {
      try {
        const health = await checkBackendHealth();
        setBackendStatus({
          isChecking: false,
          isConnected: health.isConnected,
          message: health.message,
          help: health.help
        });
      } catch (error) {
        setBackendStatus({
          isChecking: false,
          isConnected: false,
          message: '백엔드 서버 연결 확인 중 오류가 발생했습니다.',
          help: '네트워크 연결과 백엔드 서버 상태를 확인해주세요.'
        });
      }
    };

    checkStatus();
  }, [checkCount]);

  const handleRefresh = () => {
    setBackendStatus(prev => ({ ...prev, isChecking: true }));
    setCheckCount(prev => prev + 1);
  };

  // If backend is connected, don't show anything
  if (backendStatus.isConnected) {
    return null;
  }

  return (
    <Collapse in={expanded}>
      <Paper 
        elevation={3} 
        sx={{ 
          position: 'fixed', 
          bottom: 0, 
          left: 0, 
          right: 0, 
          zIndex: 1000, 
          m: 2,
          p: 0
        }}
      >
        <Alert 
          severity={backendStatus.isChecking ? "info" : "error"}
          action={
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <Button 
                color="inherit" 
                size="small" 
                onClick={handleRefresh}
                startIcon={<RefreshIcon />}
                disabled={backendStatus.isChecking}
              >
                {backendStatus.isChecking ? '확인 중...' : '다시 확인'}
              </Button>
              <Button 
                color="inherit" 
                size="small" 
                onClick={() => setExpanded(false)}
              >
                닫기
              </Button>
            </Box>
          }
        >
          <AlertTitle>
            {backendStatus.isChecking 
              ? '백엔드 서버 연결 확인 중...' 
              : '백엔드 서버 연결 실패'}
          </AlertTitle>
          <Typography>{backendStatus.message}</Typography>
          
          {backendStatus.help && (
            <Box sx={{ mt: 1, p: 1, backgroundColor: 'rgba(0,0,0,0.03)', borderRadius: 1 }}>
              <Typography variant="body2" component="pre" sx={{ fontFamily: 'monospace', whiteSpace: 'pre-wrap' }}>
                {backendStatus.help}
              </Typography>
            </Box>
          )}
        </Alert>
      </Paper>
    </Collapse>
  );
};

export default BackendStatusCheck; 