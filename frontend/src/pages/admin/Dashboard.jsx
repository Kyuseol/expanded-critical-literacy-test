import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { adminAPI } from '../../services/api';
import {
  Box,
  Container,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  Divider,
  Alert,
  CircularProgress,
  Tab,
  Tabs,
  Button,
  ButtonGroup
} from '@mui/material';
import { DataGrid } from '@mui/x-data-grid';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
} from 'chart.js';
import { Bar, Pie } from 'react-chartjs-2';
import { 
  QuestionMark as QuestionIcon,
  Dashboard as DashboardIcon,
  ExitToApp as LogoutIcon 
} from '@mui/icons-material';

// Chart.js 등록
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const Dashboard = () => {
  const { isAuthenticated, isAdmin } = useAuth();
  const navigate = useNavigate();
  
  const [questionStats, setQuestionStats] = useState([]);
  const [userStats, setUserStats] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [tabValue, setTabValue] = useState(0);

  // 인증 및 권한 확인
  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }
    
    if (!isAdmin) {
      navigate('/');
      return;
    }
    
    fetchStats();
  }, [isAuthenticated, isAdmin, navigate]);

  // 통계 데이터 가져오기
  const fetchStats = async () => {
    try {
      setLoading(true);
      const [questionResponse, userResponse] = await Promise.all([
        adminAPI.getQuestionStats(),
        adminAPI.getUserStats()
      ]);
      setQuestionStats(questionResponse.data);
      setUserStats(userResponse.data);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    } finally {
      setLoading(false);
    }
  };

  // 탭 변경 핸들러
  const handleTabChange = (event, newValue) => {
    setTabValue(newValue);
  };

  // 문항 통계 차트 데이터
  const questionChartData = {
    labels: questionStats.map(q => (q.title ? q.title.substring(0, 15) + (q.title.length > 15 ? '...' : '') : '제목 없음')),
    datasets: [
      {
        label: '정답률 (%)',
        data: questionStats.map(q => q.correct_percentage !== undefined ? q.correct_percentage : 0),
        backgroundColor: 'rgba(54, 162, 235, 0.5)',
        borderColor: 'rgba(54, 162, 235, 1)',
        borderWidth: 1
      }
    ]
  };

  // 사용자 점수 분포 차트 데이터
  const scoreDistributionData = {
    labels: ['90-100', '80-89', '70-79', '60-69', '0-59'],
    datasets: [
      {
        label: '학생 수',
        data: [
          userStats.filter(u => u.score_percentage !== undefined && u.score_percentage >= 90).length,
          userStats.filter(u => u.score_percentage !== undefined && u.score_percentage >= 80 && u.score_percentage < 90).length,
          userStats.filter(u => u.score_percentage !== undefined && u.score_percentage >= 70 && u.score_percentage < 80).length,
          userStats.filter(u => u.score_percentage !== undefined && u.score_percentage >= 60 && u.score_percentage < 70).length,
          userStats.filter(u => u.score_percentage === undefined || u.score_percentage < 60).length
        ],
        backgroundColor: [
          'rgba(75, 192, 192, 0.5)',
          'rgba(54, 162, 235, 0.5)',
          'rgba(255, 206, 86, 0.5)',
          'rgba(255, 159, 64, 0.5)',
          'rgba(255, 99, 132, 0.5)'
        ],
        borderColor: [
          'rgba(75, 192, 192, 1)',
          'rgba(54, 162, 235, 1)',
          'rgba(255, 206, 86, 1)',
          'rgba(255, 159, 64, 1)',
          'rgba(255, 99, 132, 1)'
        ],
        borderWidth: 1
      }
    ]
  };

  // 사용자 통계 테이블 컬럼
  const userColumns = [
    { field: 'student_id', headerName: '학번', width: 120 },
    { field: 'name', headerName: '이름', width: 150 },
    { field: 'total_score', headerName: '총점', width: 100 },
    { field: 'max_score', headerName: '만점', width: 100 },
    { 
      field: 'score_percentage', 
      headerName: '백분율', 
      width: 120,
      renderCell: (params) => params.value !== undefined ? `${params.value.toFixed(1)}%` : '0%'
    },
    { 
      field: 'completed_at', 
      headerName: '완료 시간', 
      width: 180,
      valueFormatter: (params) => params.value ? new Date(params.value).toLocaleString() : '-'
    }
  ];

  if (loading && !questionStats.length && !userStats.length) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <CircularProgress />
      </Box>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 4 }}>
      {/* 관리자 네비게이션 메뉴 */}
      <Paper sx={{ p: 2, mb: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Typography variant="h4" component="h1">
            관리자 대시보드
          </Typography>
          
          <ButtonGroup variant="contained" sx={{ gap: 1 }}>
            <Button
              startIcon={<DashboardIcon />}
              onClick={() => navigate('/admin')}
              disabled={window.location.pathname === '/admin'}
            >
              대시보드
            </Button>
            <Button
              startIcon={<QuestionIcon />}
              onClick={() => navigate('/admin/questions')}
            >
              문항 관리
            </Button>
            <Button
              startIcon={<LogoutIcon />}
              onClick={() => {
                if (window.confirm('로그인 페이지로 이동하시겠습니까?')) {
                  navigate('/login');
                }
              }}
              variant="outlined"
              color="secondary"
            >
              로그아웃
            </Button>
          </ButtonGroup>
        </Box>
      </Paper>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      
      <Paper sx={{ p: 3, mb: 3 }}>
        <Typography variant="h5" gutterBottom>통계 대시보드</Typography>
        
        <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
          <Tabs value={tabValue} onChange={handleTabChange}>
            <Tab label="문항 통계" />
            <Tab label="사용자 통계" />
          </Tabs>
        </Box>
        
        {tabValue === 0 ? (
          <Box>
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>문항별 정답률</Typography>
                    <Box sx={{ height: 300 }}>
                      <Bar
                        data={questionChartData}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                          scales: {
                            y: {
                              beginAtZero: true,
                              max: 100,
                              title: {
                                display: true,
                                text: '정답률 (%)'
                              }
                            }
                          }
                        }}
                      />
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>문항 시도 횟수</Typography>
                    <Box sx={{ height: 300 }}>
                      <Bar
                        data={{
                          labels: questionStats.map(q => q.title ? q.title.substring(0, 15) + (q.title.length > 15 ? '...' : '') : '제목 없음'),
                          datasets: [
                            {
                              label: '시도 횟수',
                              data: questionStats.map(q => q.attempt_count !== undefined ? q.attempt_count : 0),
                              backgroundColor: 'rgba(75, 192, 192, 0.5)',
                              borderColor: 'rgba(75, 192, 192, 1)',
                              borderWidth: 1
                            }
                          ]
                        }}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                        }}
                      />
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>문항 상세 통계</Typography>
                    <div style={{ height: 400, width: '100%' }}>
                      <DataGrid
                        rows={questionStats}
                        columns={[
                          { field: 'id', headerName: 'ID', width: 70 },
                          { field: 'title', headerName: '제목', width: 200 },
                          { field: 'question_type', headerName: '유형', width: 120 },
                          { field: 'attempt_count', headerName: '시도 횟수', width: 120 },
                          { 
                            field: 'correct_count', 
                            headerName: '정답 횟수', 
                            width: 120 
                          },
                          { 
                            field: 'correct_percentage', 
                            headerName: '정답률', 
                            width: 120,
                            renderCell: (params) => params.value !== undefined ? `${params.value.toFixed(1)}%` : '0%'
                          },
                          { 
                            field: 'avg_score', 
                            headerName: '평균 점수', 
                            width: 120,
                            renderCell: (params) => params.value !== undefined ? params.value.toFixed(2) : '0'
                          }
                        ]}
                        getRowId={(row) => row.question_id}
                        pageSize={5}
                        rowsPerPageOptions={[5, 10, 20]}
                        disableSelectionOnClick
                      />
                    </div>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </Box>
        ) : (
          <Box>
            <Grid container spacing={3}>
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>점수 분포</Typography>
                    <Box sx={{ height: 300 }}>
                      <Pie
                        data={scoreDistributionData}
                        options={{
                          responsive: true,
                          maintainAspectRatio: false,
                        }}
                      />
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12} md={6}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>평가 요약</Typography>
                    <Box sx={{ p: 2 }}>
                      <Typography variant="body1">
                        총 응시자: {userStats.length}명
                      </Typography>
                      <Typography variant="body1">
                        평균 점수: {userStats.length && userStats.some(u => u.score_percentage !== undefined) ? (userStats.filter(u => u.score_percentage !== undefined).reduce((sum, user) => sum + user.score_percentage, 0) / userStats.filter(u => u.score_percentage !== undefined).length).toFixed(1) : 0}%
                      </Typography>
                      <Typography variant="body1">
                        최고 점수: {userStats.length && userStats.some(u => u.score_percentage !== undefined) ? Math.max(...userStats.filter(u => u.score_percentage !== undefined).map(u => u.score_percentage)).toFixed(1) : 0}%
                      </Typography>
                      <Typography variant="body1">
                        최저 점수: {userStats.length && userStats.some(u => u.score_percentage !== undefined) ? Math.min(...userStats.filter(u => u.score_percentage !== undefined).map(u => u.score_percentage)).toFixed(1) : 0}%
                      </Typography>
                    </Box>
                  </CardContent>
                </Card>
              </Grid>
              
              <Grid item xs={12}>
                <Card>
                  <CardContent>
                    <Typography variant="h6" gutterBottom>사용자 상세 통계</Typography>
                    <div style={{ height: 400, width: '100%' }}>
                      <DataGrid
                        rows={userStats}
                        columns={userColumns}
                        getRowId={(row) => row.student_id}
                        pageSize={5}
                        rowsPerPageOptions={[5, 10, 20]}
                        disableSelectionOnClick
                      />
                    </div>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          </Box>
        )}
      </Paper>
    </Container>
  );
};

export default Dashboard; 