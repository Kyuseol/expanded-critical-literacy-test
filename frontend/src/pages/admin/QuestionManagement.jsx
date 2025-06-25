import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../contexts/AuthContext';
import { adminAPI } from '../../services/api';
import {
  Box,
  Container,
  Paper,
  Typography,
  Button,
  TextField,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  DialogContentText,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  IconButton,
  Alert,
  CircularProgress,
  Snackbar,
  Grid,
  Divider,
  ButtonGroup
} from '@mui/material';
import { DataGrid } from '@mui/x-data-grid';
import {
  Add as AddIcon,
  Edit as EditIcon,
  Delete as DeleteIcon,
  UploadFile as UploadFileIcon,
  Visibility as VisibilityIcon,
  Share as ShareIcon,
  FileDownload as FileDownloadIcon,
  Refresh as RefreshIcon,
  ThumbUp as ThumbUpIcon,
  ThumbDown as ThumbDownIcon,
  ContentCopy as ContentCopyIcon,
  Close as CloseIcon,
  QuestionMark as QuestionIcon,
  Dashboard as DashboardIcon,
  ExitToApp as LogoutIcon
} from '@mui/icons-material';
import QuestionForm from '../../components/admin/QuestionForm';
import Radio from '@mui/material/Radio';
import RadioGroup from '@mui/material/RadioGroup';
import FormControlLabel from '@mui/material/FormControlLabel';

const QuestionManagement = () => {
  const { isAuthenticated, isAdmin } = useAuth();
  const navigate = useNavigate();
  
  // 테스트 데이터 삭제 및 빈 배열로 초기화
  const [questions, setQuestions] = useState([]); // API 데이터로만 동작하도록 수정
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [openForm, setOpenForm] = useState(false);
  const [openUpload, setOpenUpload] = useState(false);
  const [openDelete, setOpenDelete] = useState(false);
  const [selectedQuestion, setSelectedQuestion] = useState(null);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'success' });
  const [file, setFile] = useState(null);
  const [openPreview, setOpenPreview] = useState(false);
  const [previewQuestion, setPreviewQuestion] = useState(null);
  const [selectedPreviewSource, setSelectedPreviewSource] = useState(null);
  const [confirmDialog, setConfirmDialog] = useState({
    open: false,
    title: '',
    message: '',
    onConfirm: null
  });

  // 문항 불러오기
  const fetchQuestions = async () => {
    setLoading(true);
    setError('');
    
    try {
      // API 호출
      const response = await adminAPI.fetchQuestions();
      
      // API 응답이 있으면 그것을 사용
      if (response && Array.isArray(response) && response.length > 0) {
        console.log("관리자 API에서 문항 데이터를 가져왔습니다:", response);
        setQuestions(response);
      } else {
        setError('문항 데이터가 없습니다.');
      }
    } catch (err) {
      console.error("API 호출 중 오류:", err);
      
      // 에러 세부 정보 로깅 (디버깅용)
      if (err.response) {
        console.error("백엔드 응답 오류:", err.response.data);
        console.error("상태 코드:", err.response.status);
      }
      
      setError(err.message || '문항을 불러오는 중 오류가 발생했습니다.');
    } finally {
      setLoading(false);
    }
  };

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
    
    // API 연동 활성화
    fetchQuestions();
  }, [isAuthenticated, isAdmin, navigate]);

  // 문항 추가/수정 폼 열기
  const handleOpenForm = (question = null) => {
    // 선택된 문항을 클론하여 작업 (참조 끊기)
    let preparedQuestion = null;
    
    if (question) {
      console.log("폼에 표시할 문항 데이터:", question);
      
      // 문항 데이터 복제 및 필드 매핑
      preparedQuestion = {
        ...question,
        // stem/prompt 필드 매핑
        prompt: question.prompt || question.stem || '',
        
        // 출처 데이터 확인 및 처리
        sources: Array.isArray(question.sources) && question.sources.length > 0 
          ? question.sources.map(source => ({
              title: source.title || '',
              content: source.content || ''
            })) 
          : [
              { title: '', content: '' },
              { title: '', content: '' },
              { title: '', content: '' }
            ],
            
        // 하위 문항 데이터 확인 및 처리
        sub_questions: Array.isArray(question.sub_questions) && question.sub_questions.length > 0
          ? question.sub_questions.map(sq => ({
              stem: sq.stem || '',
              question_type: sq.question_type || 'mcq',
              options: Array.isArray(sq.options) && sq.options.length > 0 
                ? sq.options 
                : ['기사에 사용된 감정적인 언어와 어조', '연구를 수행한 과학자들의 소속 기관과 연구 방법론', '기사가 게재된 웹사이트의 디자인과 인터페이스', '기사 작성자의 소셜 미디어 프로필'],
              correct_answer: sq.correct_answer || '',
              difficulty: sq.difficulty || 0.5,
              explanation: sq.explanation || ''
            }))
          : [
              {
                stem: '',
                question_type: 'mcq',
                options: ['기사에 사용된 감정적인 언어와 어조', '연구를 수행한 과학자들의 소속 기관과 연구 방법론', '기사가 게재된 웹사이트의 디자인과 인터페이스', '기사 작성자의 소셜 미디어 프로필'],
                correct_answer: '',
                difficulty: 0.5,
                explanation: ''
              },
              {
                stem: '',
                question_type: 'mcq',
                options: ['', '', '', ''],
                correct_answer: '',
                difficulty: 0.5,
                explanation: ''
              },
              {
                stem: '',
                question_type: 'mcq',
                options: ['', '', '', ''],
                correct_answer: '',
                difficulty: 0.5,
                explanation: ''
              },
              {
                stem: '',
                question_type: 'mcq',
                options: ['', '', '', ''],
                correct_answer: '',
                difficulty: 0.5,
                explanation: ''
              }
            ],
            
        // 태그 데이터 확인
        tags: Array.isArray(question.tags) ? question.tags : []
      };
    }
    
    setSelectedQuestion(preparedQuestion);
    setOpenForm(true);
  };

  // 문항 삭제 확인 다이얼로그 열기
  const handleOpenDelete = (question) => {
    setSelectedQuestion(question);
    setOpenDelete(true);
  };

  // 문항 저장 (추가 or 수정)
  const handleSaveQuestion = async (questionData) => {
    console.log('문항 저장 시작:', questionData);
    setLoading(true);

    try {
      // 문항 유형에 따라 처리 로직 구분
      const questionType = questionData.question_type || 'mcq';
      console.log('문항 유형:', questionType);

      // 변환할 데이터 준비
      const transformedData = {
        title: questionData.title || '',
        stem: questionData.prompt || '', // frontend의 prompt는 backend의 stem으로
        question_type: questionType,
        difficulty: 0.5, // 기본값
        tags: (questionData.tags || []).filter(tag => tag.trim()),
        explanation: '',
        ai_response: questionData.ai_response || '',
        // 복합 구조 추가
        sub_questions: questionData.sub_questions || [],
        sources: questionData.sources || []
      };

      // 문항 유형별 데이터 처리
      if (questionType === 'mcq') {
        // 선다형 문항 처리
        const firstValidSubQuestion = (questionData.sub_questions || [])
          .find(sq => sq.stem && sq.stem.trim());
        
        if (firstValidSubQuestion) {
          transformedData.options = firstValidSubQuestion.options || [];
          transformedData.correct_answer = firstValidSubQuestion.correct_answer || '';
          transformedData.difficulty = firstValidSubQuestion.difficulty || 0.5;
          transformedData.explanation = firstValidSubQuestion.explanation || '';
        }
      } 
      else if (questionType === 'drag_drop') {
        // 드래그 앤 드롭 문항 처리
        transformedData.drag_items = questionData.drag_items || [];
        transformedData.drop_targets = questionData.drop_targets || [];
        transformedData.drag_drop_mapping = questionData.drag_drop_mapping || [];
      } 
      else if (questionType === 'ox_check') {
        // OX 체크 문항 처리
        transformedData.ox_statements = questionData.ox_statements || [];
        transformedData.ox_answers = questionData.ox_answers || [];
      }
      else if (questionType === 'sentence_highlight') {
        // 문장 하이라이트 문항 처리
        const firstValidSubQuestion = (questionData.sub_questions || [])
          .find(sq => sq.text_block && sq.text_block.trim());
        
        if (firstValidSubQuestion) {
          transformedData.text_block = firstValidSubQuestion.text_block || '';
          transformedData.text_sentences = firstValidSubQuestion.text_sentences || [];
          transformedData.highlight_instruction = firstValidSubQuestion.highlight_instruction || '';
          transformedData.correct_sentences = (firstValidSubQuestion.correct_sentences || []).map(String);
          transformedData.difficulty = firstValidSubQuestion.difficulty || 0.5;
          transformedData.explanation = firstValidSubQuestion.explanation || '';
        }
      }

      console.log('변환된 데이터:', JSON.stringify(transformedData, null, 2));

      // API 응답 변수 선언
      let response;
      
      // 기존 ID가 있으면 문항 수정, 없으면 신규 생성
      if (questionData.id) {
        console.log(`문항 ID ${questionData.id} 수정 요청`);
        
        // Set timeout for the save operation
        const timeoutPromise = new Promise((_, reject) => 
          setTimeout(() => reject(new Error('요청 시간 초과')), 20000)
        );
        
        // Race between the actual save and a timeout
        response = await Promise.race([
          adminAPI.updateQuestion(questionData.id, transformedData),
          timeoutPromise
        ]);
        
        // 수정 성공 메시지
        showSnackbar('문항이 성공적으로 수정되었습니다!', 'success');
      } else {
        console.log('신규 문항 생성 요청');
        
        // Set timeout for the save operation
        const timeoutPromise = new Promise((_, reject) => 
          setTimeout(() => reject(new Error('요청 시간 초과')), 20000)
        );
        
        try {
          // Race between the actual save and a timeout
          response = await Promise.race([
            adminAPI.createQuestion(transformedData),
            timeoutPromise
          ]);
          
          // 저장된 문항의 ID
          const savedQuestionId = response.id;
          console.log(`문항이 ID ${savedQuestionId}로 생성됨`);
          
          // 생성 성공 메시지
          showSnackbar('문항이 성공적으로 저장되었습니다!', 'success');
        } catch (saveError) {
          console.error('문항 저장 실패:', saveError);
          
          // Check if this is a "possibly successful" error (API succeeded but verification failed)
          if (saveError.possiblySuccessful) {
            // We got a success response from API but verification failed
            console.warn('문항이 생성되었지만 확인할 수 없습니다:', saveError.questionData);
            
            setConfirmDialog({
              open: true,
              title: '데이터베이스 확인 실패',
              message: '문항이 생성되었을 수 있지만, 데이터베이스에서 확인할 수 없습니다. 새로고침하여 확인하시겠습니까?',
              onConfirm: async () => {
                setConfirmDialog({ ...confirmDialog, open: false });
                await fetchQuestions();
              }
            });
            
            // Close form regardless
            setOpenForm(false);
            setSelectedQuestion(null);
          
            // Regular error handling
            let errorMessage = '문항 저장 중 오류가 발생했습니다.';
            
            if (saveError.errors && Array.isArray(saveError.errors)) {
              errorMessage = `오류: ${saveError.errors.join(', ')}`;
            } else if (saveError.message) {
              errorMessage = `오류: ${saveError.message}`;
            } else if (saveError.response && saveError.response.data) {
              if (saveError.response.data.detail) {
                errorMessage = `오류: ${saveError.response.data.detail}`;
              } else if (saveError.response.data.message) {
                errorMessage = `오류: ${saveError.response.data.message}`;
              }
            }
            
            showSnackbar(errorMessage, 'error');
          }
          
          setLoading(false);
          return;
        }
      }
      
      // 문항 목록 새로고침
      console.log("Calling fetchQuestions to refresh the data grid...");
      await fetchQuestions();
      console.log("fetchQuestions completed, questions state should be updated");
      
      // 폼 닫기
      setOpenForm(false);
      setSelectedQuestion(null);
      
    } catch (error) {
      console.error('문항 저장 중 오류 발생:', error);
      
      // 오류 세부 정보 확인 및 메시지 표시
      let errorMessage = '문항 저장 중 오류가 발생했습니다.';
      
      if (error.response && error.response.data) {
        if (error.response.data.detail) {
          errorMessage = `오류: ${error.response.data.detail}`;
        } else if (error.response.data.message) {
          errorMessage = `오류: ${error.response.data.message}`;
        }
      } else if (error.message) {
        errorMessage = `오류: ${error.message}`;
      }
      
      showSnackbar(errorMessage, 'error');
    } finally {
      setLoading(false);
    }
  };

  // 문항이 데이터베이스에 실제로 저장되었는지 확인
  const verifyQuestionSaved = async (questionId) => {
    try {
      console.log(`문항 ID ${questionId} 저장 확인 중...`);
      
      // 5초 대기 (데이터베이스 저장 시간 고려)
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // 문항 목록 다시 불러오기
      const response = await adminAPI.fetchQuestions();
      
      // 해당 ID의 문항이 있는지 확인
      const foundQuestion = response.find(q => q.id === questionId);
      
      if (foundQuestion) {
        console.log(`문항 ID ${questionId} 저장 확인 성공!`);
        return true;
      } else {
        console.warn(`문항 ID ${questionId}를 데이터베이스에서 찾을 수 없습니다.`);
        return false;
      }
    } catch (error) {
      console.error(`문항 저장 확인 중 오류:`, error);
      return false;
    }
  };

  // 문항 삭제
  const handleDeleteQuestion = async () => {
    if (!selectedQuestion) return;
    
    try {
      setLoading(true);
      // API 연동 시도
      try {
        await adminAPI.deleteQuestion(selectedQuestion.id);
      } catch (err) {
        console.warn("API 연결 실패, 클라이언트 측에서만 삭제됩니다:", err);
      }
      
      // 테스트용 로직
      setQuestions(questions.filter(q => q.id !== selectedQuestion.id));
      
      showSnackbar('문항이 성공적으로 삭제되었습니다.');
      setOpenDelete(false);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
      showSnackbar('문항 삭제에 실패했습니다.', 'error');
    } finally {
      setLoading(false);
    }
  };

  // CSV 파일 업로드
  const handleUploadFile = async () => {
    if (!file) {
      showSnackbar('파일을 선택해주세요.', 'warning');
      return;
    }
    
    try {
      setLoading(true);
      const formData = new FormData();
      formData.append('file', file);
      
      // API 호출하여 CSV 파일 업로드
      const response = await adminAPI.uploadQuestions(formData);
      console.log('CSV 업로드 응답:', response.data);
      
      showSnackbar('문항이 성공적으로 업로드되었습니다.');
      setOpenUpload(false);
      setFile(null);
      
      // 문항 목록 갱신
      setTimeout(() => {
        fetchQuestions();
      }, 500);
    } catch (err) {
      console.error('CSV 업로드 오류:', err);
      let errorMessage = '파일 업로드에 실패했습니다.';
      
      if (err.response) {
        console.error('응답 데이터:', err.response.data);
        errorMessage = `서버 오류: ${err.response.status} - ${JSON.stringify(err.response.data)}`;
      } else if (err.request) {
        errorMessage = '서버 응답이 없습니다. 네트워크 연결을 확인하세요.';
      }
      
      setError(err.response?.data?.detail || err.message);
      showSnackbar(errorMessage, 'error');
    } finally {
      setLoading(false);
    }
  };

  // 스낵바 표시
  const showSnackbar = (message, severity = 'success') => {
    setSnackbar({ open: true, message, severity });
  };

  // 스낵바 닫기
  const handleCloseSnackbar = () => {
    setSnackbar({ ...snackbar, open: false });
  };

  // 마이그레이션 핸들러 함수 추가


  const handleMigrateToSqlite = async () => {
    // Open confirmation dialog for PostgreSQL → SQLite migration
    setConfirmDialog({
      open: true,
      title: 'PostgreSQL → SQLite 마이그레이션 확인',
      message: 'PostgreSQL의 모든 문항 데이터를 SQLite로 복사하시겠습니까? 이 작업은 SQLite의 기존 데이터를 모두 삭제하고 대체합니다.',
      onConfirm: async () => {
        setConfirmDialog({ ...confirmDialog, open: false });
        setLoading(true);
        
        try {
          const response = await adminAPI.migrateQuestionsToSqlite();
          console.log('PostgreSQL → SQLite 마이그레이션 결과:', response.data);
          
          // 마이그레이션된 문항 개수 확인 (response.data가 배열인지 검증)
          const migratedData = response.data || [];
          const migratedCount = Array.isArray(migratedData) ? migratedData.length : 0;
          
          setSnackbar({
            open: true,
            message: `${migratedCount}개 문항이 PostgreSQL에서 SQLite로 성공적으로 마이그레이션되었습니다.`,
            severity: 'success'
          });
          
          // 문항 목록 새로고침
          await fetchQuestions();
        } catch (error) {
          console.error('PostgreSQL → SQLite 마이그레이션 오류:', error);
          
          setSnackbar({
            open: true,
            message: `PostgreSQL → SQLite 마이그레이션 중 오류가 발생했습니다: ${error.message || '알 수 없는 오류'}`,
            severity: 'error'
          });
        } finally {
          setLoading(false);
        }
      }
    });
  };

  // DataGrid 컬럼 정의
  const columns = [
    { field: 'id', headerName: 'ID', width: 70 },
    { field: 'title', headerName: '제목', width: 200 },
    { 
      field: 'prompt', 
      headerName: '프롬프트', 
      width: 200,
      valueGetter: (params) => {
        // Use stem as fallback when prompt is undefined
        return params.row.prompt || params.row.stem || 'undefined';
      }
    },
    { 
      field: 'sources', 
      headerName: '출처 수', 
      width: 100,
      valueGetter: (params) => params.row.sources?.length || 0
    },
    { 
      field: 'sub_questions', 
      headerName: '하위 문항 수', 
      width: 100,
      valueGetter: (params) => params.row.sub_questions?.length || 0
    },
    { field: 'tags', headerName: '태그', width: 200,
      renderCell: (params) => (
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
          {params.row.tags && params.row.tags.length > 0 ? (
            params.row.tags.map((tag, index) => (
              <Chip key={index} label={tag} size="small" />
            ))
          ) : (
            <Typography variant="body2" color="text.secondary">없음</Typography>
          )}
        </Box>
      )
    },
    { 
      field: 'actions', 
      headerName: '동작', 
      width: 180,
      renderCell: (params) => (
        <Box>
          <IconButton 
            color="primary" 
            onClick={() => handlePreview(params.row)}
            size="small"
          >
            <VisibilityIcon />
          </IconButton>
          <IconButton 
            color="secondary" 
            onClick={() => handleOpenForm(params.row)}
            size="small"
          >
            <EditIcon />
          </IconButton>
          <IconButton 
            color="error" 
            onClick={() => handleOpenDelete(params.row)}
            size="small"
          >
            <DeleteIcon />
          </IconButton>
        </Box>
      ),
    },
  ];

  // 미리보기 열기
  const handlePreview = (question) => {
    setPreviewQuestion(question);
    setSelectedPreviewSource(null);
    setOpenPreview(true);
  };

  if (loading && !questions.length) {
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
            문항 관리
          </Typography>
          
          <ButtonGroup variant="contained" sx={{ gap: 1 }}>
            <Button
              startIcon={<DashboardIcon />}
              onClick={() => navigate('/admin')}
            >
              대시보드
            </Button>
            <Button
              startIcon={<QuestionIcon />}
              onClick={() => navigate('/admin/questions')}
              disabled={window.location.pathname === '/admin/questions'}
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

      <Typography variant="h4" component="h1" gutterBottom>
        문항 관리
      </Typography>
      
      <Paper sx={{ p: 2, mb: 2 }}>
        <Box sx={{ mb: 2, display: 'flex', flexWrap: 'wrap', gap: 1 }}>
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() => handleOpenForm()}
          >
            문항 추가
          </Button>
          
          <Button
            variant="outlined"
            startIcon={<UploadFileIcon />}
            onClick={() => setOpenUpload(true)}
          >
            파일에서 가져오기
          </Button>
          
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={fetchQuestions}
            disabled={loading}
          >
            새로고침
          </Button>
          
          <Button
            variant="outlined"
            color="primary"
            startIcon={<UploadFileIcon />}
            onClick={handleMigrateToSqlite}
            disabled={loading}
          >
            마이그레이션
          </Button>
        </Box>
      </Paper>
      
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      
      <Paper sx={{ p: 3, mb: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h5">문항 목록</Typography>
        </Box>
        
        <div style={{ height: 600, width: '100%' }}>
          {console.log("DataGrid rendering with questions:", questions)}
          <DataGrid
            rows={questions}
            columns={columns}
            pageSize={10}
            rowsPerPageOptions={[10, 25, 50]}
            checkboxSelection
            disableSelectionOnClick
            loading={loading}
            getRowId={(row) => row.id || `temp-id-${Math.random()}`}
          />
        </div>
      </Paper>
      
      {/* 문항 추가/수정 다이얼로그 */}
      <Dialog 
        open={openForm} 
        onClose={() => {
          console.log("문항 추가/수정 다이얼로그 닫기");
          setOpenForm(false);
        }}
        fullWidth
        maxWidth="lg"
        disableEscapeKeyDown={false}
        disableBackdropClick={false}
      >
        <DialogTitle>
          {selectedQuestion ? '문항 수정' : '문항 추가'}
          <IconButton
            aria-label="close"
            onClick={() => setOpenForm(false)}
            sx={{
              position: 'absolute',
              right: 8,
              top: 8,
              color: (theme) => theme.palette.grey[500],
            }}
          >
            <CloseIcon />
          </IconButton>
        </DialogTitle>
        <DialogContent>
          <QuestionForm 
            initialData={selectedQuestion}
            onSave={(data) => {
              console.log("QuestionForm에서 onSave 호출됨");
              handleSaveQuestion(data);
            }}
            onCancel={() => {
              console.log("문항 폼 취소 버튼 클릭");
              setOpenForm(false);
            }}
          />
        </DialogContent>
      </Dialog>
      
      {/* 문항 삭제 확인 다이얼로그 */}
      <Dialog 
        open={openDelete} 
        onClose={() => setOpenDelete(false)}
      >
        <DialogTitle>문항 삭제</DialogTitle>
        <DialogContent>
          <Typography>
            '{selectedQuestion?.title}' 문항을 삭제하시겠습니까?
          </Typography>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDelete(false)}>취소</Button>
          <Button onClick={handleDeleteQuestion} color="error">삭제</Button>
        </DialogActions>
      </Dialog>
      
      {/* CSV 업로드 다이얼로그 */}
      <Dialog 
        open={openUpload} 
        onClose={() => setOpenUpload(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>CSV 파일 업로드</DialogTitle>
        <DialogContent>
          <Typography sx={{ mb: 2 }}>
            CSV 파일을 업로드하여 여러 문항을 한 번에 등록할 수 있습니다.
          </Typography>

          <Alert severity="info" sx={{ mb: 2 }}>
            <Typography variant="subtitle2" gutterBottom>CSV 파일 형식 안내:</Typography>
            <Typography variant="body2">
              필수 열: title, stem, question_type, correct_answer
            </Typography>
            <Typography variant="body2">
              선택 열: options(쉼표로 구분), tags(쉼표로 구분), difficulty, explanation, ai_response
            </Typography>
            <Typography variant="body2">
              복합 구조 열(JSON 문자열로 작성): 
            </Typography>
            <Typography variant="body2" sx={{ pl: 2 }}>
              • sub_questions: <code>[{"{"}stem:"문제 내용", options:["보기1","보기2"], correct_answer:"정답", ...{"}"}]</code>
            </Typography>
            <Typography variant="body2" sx={{ pl: 2 }}>
              • sources: <code>[{"{"}title:"출처 제목", content:"출처 내용", ...{"}"}]</code>
            </Typography>
          </Alert>

          <Box sx={{ mb: 2, mt: 3 }}>
            <input
              type="file"
              accept=".csv"
              onChange={(e) => setFile(e.target.files[0])}
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenUpload(false)}>취소</Button>
          <Button 
            onClick={handleUploadFile}
            variant="contained"
            disabled={!file}
          >
            업로드
          </Button>
        </DialogActions>
      </Dialog>
      
      {/* 미리보기 대화상자 */}
      <Dialog 
        open={openPreview} 
        onClose={() => setOpenPreview(false)}
        fullWidth
        maxWidth="md"
      >
        <DialogTitle>
          <Box display="flex" justifyContent="space-between" alignItems="center">
            문제 미리보기
            <IconButton onClick={() => setOpenPreview(false)}>
              <CloseIcon />
            </IconButton>
          </Box>
        </DialogTitle>
        <DialogContent>
          {previewQuestion && (
            <Box>
              <Typography variant="h6" gutterBottom>문제</Typography>
              <Paper elevation={1} sx={{ p: 2, mb: 3, bgcolor: '#f5f5f5' }}>
                <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                  {previewQuestion.prompt}
                </Typography>
              </Paper>
              
              {previewQuestion.ai_response && (
                <>
                  <Typography variant="h6" gutterBottom>AI 반응</Typography>
                  <Paper elevation={1} sx={{ p: 2, mb: 3, bgcolor: '#f5f5f5' }}>
                    <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                      {previewQuestion.ai_response}
                    </Typography>
                  </Paper>
                </>
              )}
              
              {previewQuestion.sources && previewQuestion.sources.length > 0 && (
                <>
                  <Typography variant="h6" gutterBottom>자료</Typography>
                  <Box sx={{ mb: 3 }}>
                    {previewQuestion.sources.map((source, index) => (
                      <Button 
                        key={index}
                        variant={selectedPreviewSource === source ? "contained" : "outlined"}
                        sx={{ mr: 1, mb: 1 }}
                        onClick={() => setSelectedPreviewSource(selectedPreviewSource === source ? null : source)}
                      >
                        자료 {index + 1}
                      </Button>
                    ))}
                    
                    {selectedPreviewSource && (
                      <Paper elevation={1} sx={{ p: 2, mt: 2, bgcolor: '#f5f5f5' }}>
                        <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                          {selectedPreviewSource.content}
                        </Typography>
                      </Paper>
                    )}
                  </Box>
                </>
              )}
              
              {previewQuestion.sub_questions && previewQuestion.sub_questions.length > 0 && (
                <>
                  <Typography variant="h6" gutterBottom>하위 문제</Typography>
                  <Box sx={{ mb: 3 }}>
                    {previewQuestion.sub_questions.map((question, index) => (
                      <Paper key={index} elevation={1} sx={{ p: 2, mb: 2, bgcolor: '#f5f5f5' }}>
                        <Typography variant="subtitle1" gutterBottom>
                          {index + 1}. {question.stem || '문제 내용 없음'}
                        </Typography>
                        {question.options && question.options.length > 0 && (
                          <FormControl component="fieldset" sx={{ mt: 1 }}>
                            <RadioGroup>
                              {question.options.map((option, optIndex) => (
                                <FormControlLabel
                                  key={optIndex}
                                  value={option}
                                  control={<Radio 
                                    checked={option === question.correct_answer}
                                    disabled 
                                  />}
                                  label={option}
                                />
                              ))}
                            </RadioGroup>
                          </FormControl>
                        )}
                        {question.explanation && (
                          <Box sx={{ mt: 2, pt: 2, borderTop: '1px dashed #ccc' }}>
                            <Typography variant="body2" color="textSecondary">
                              <strong>해설:</strong> {question.explanation}
                            </Typography>
                          </Box>
                        )}
                      </Paper>
                    ))}
                  </Box>
                </>
              )}
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button 
            startIcon={<ShareIcon />} 
            onClick={() => console.log('공유 기능')}
          >
            공유
          </Button>
          <Button 
            startIcon={<FileDownloadIcon />} 
            onClick={() => console.log('다운로드 기능')}
          >
            다운로드
          </Button>
          <Button 
            startIcon={<RefreshIcon />} 
            onClick={() => console.log('새로고침 기능')}
          >
            새로고침
          </Button>
          <Button 
            startIcon={<ContentCopyIcon />} 
            onClick={() => console.log('복사 기능')}
          >
            복사
          </Button>
        </DialogActions>
      </Dialog>
      
      {/* Add Confirmation Dialog */}
      <Dialog
        open={confirmDialog.open}
        onClose={() => setConfirmDialog({ ...confirmDialog, open: false })}
      >
        <DialogTitle>{confirmDialog.title}</DialogTitle>
        <DialogContent>
          <DialogContentText>{confirmDialog.message}</DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConfirmDialog({ ...confirmDialog, open: false })} color="primary">
            취소
          </Button>
          <Button onClick={confirmDialog.onConfirm} color="primary" autoFocus>
            확인
          </Button>
        </DialogActions>
      </Dialog>
      
      {/* 스낵바 */}
      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={handleCloseSnackbar}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert 
          onClose={handleCloseSnackbar} 
          severity={snackbar.severity}
          sx={{ width: '100%' }}
        >
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Container>
  );
};

export default QuestionManagement; 