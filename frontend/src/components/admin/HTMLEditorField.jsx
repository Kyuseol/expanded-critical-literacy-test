import React, { useState } from 'react';
import { 
  TextField, 
  Box, 
  Typography, 
  Alert, 
  Accordion, 
  AccordionSummary,
  AccordionDetails,
  Chip,
  Paper
} from '@mui/material';
import { ExpandMore as ExpandMoreIcon } from '@mui/icons-material';
import SafeHTMLRenderer from '../common/SafeHTMLRenderer';

/**
 * 제한적 HTML을 편집할 수 있는 관리자 전용 필드
 */
const HTMLEditorField = ({ 
  label, 
  value, 
  onChange, 
  multiline = true, 
  rows = 4,
  helperText,
  error,
  ...props 
}) => {
  const [showPreview, setShowPreview] = useState(false);

  return (
    <Box>
      <TextField
        fullWidth
        label={label}
        value={value || ''}
        onChange={onChange}
        multiline={multiline}
        rows={rows}
        helperText={helperText}
        error={error}
        {...props}
      />
      
      {/* HTML 사용 가이드 */}
      <Accordion sx={{ mt: 1 }}>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Typography variant="caption">지원되는 HTML 태그 보기</Typography>
        </AccordionSummary>
        <AccordionDetails>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <Typography variant="body2" color="text.secondary">
              보안을 위해 아래 태그들만 사용할 수 있습니다:
            </Typography>
            
            <Box>
              <Typography variant="subtitle2" gutterBottom>이미지</Typography>
              <Chip 
                label="<img src='URL' alt='설명' width='300' height='200'>" 
                variant="outlined" 
                size="small" 
                sx={{ mr: 1 }}
              />
            </Box>
            
            <Box>
              <Typography variant="subtitle2" gutterBottom>텍스트 강조</Typography>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mb: 1 }}>
                {['<b>굵게</b>', '<strong>강조</strong>', '<i>기울임</i>', '<em>강조</em>', '<u>밑줄</u>'].map(tag => (
                  <Chip key={tag} label={tag} variant="outlined" size="small" />
                ))}
              </Box>
              <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1 }}>
                예시: <code>&lt;b&gt;중요한 내용&lt;/b&gt;</code>, <code>&lt;i&gt;기울임 텍스트&lt;/i&gt;</code>
              </Typography>
            </Box>
            
            <Box>
              <Typography variant="subtitle2" gutterBottom>색깔 및 스타일</Typography>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5, mb: 1 }}>
                {['<span style="color: red">빨강</span>', '<span style="background-color: yellow">배경</span>', '<span style="font-weight: bold">굵게</span>'].map(tag => (
                  <Chip key={tag} label={tag} variant="outlined" size="small" />
                ))}
              </Box>
              <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1 }}>
                예시: <code>&lt;span style="color: #ff0000;"&gt;빨간 텍스트&lt;/span&gt;</code><br/>
                <code>&lt;span style="background-color: #ffff00;"&gt;노란 배경&lt;/span&gt;</code><br/>
                <code>&lt;p style="color: blue; font-weight: bold;"&gt;파란색 굵은 문단&lt;/p&gt;</code>
              </Typography>
            </Box>
            
            <Box>
              <Typography variant="subtitle2" gutterBottom>표</Typography>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                {['<table>', '<thead>', '<tbody>', '<tr>', '<th>', '<td>'].map(tag => (
                  <Chip key={tag} label={tag} variant="outlined" size="small" />
                ))}
              </Box>
            </Box>
            
            <Box>
              <Typography variant="subtitle2" gutterBottom>기본 포맷</Typography>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 0.5 }}>
                {['<p>', '<br>', '<sup>', '<sub>', '<div>'].map(tag => (
                  <Chip key={tag} label={tag} variant="outlined" size="small" />
                ))}
              </Box>
            </Box>
            
            <Alert severity="info" variant="outlined" sx={{ mt: 2 }}>
              <Typography variant="body2" component="div">
                <strong>지원되는 색깔 형식:</strong><br/>
                • 색상 이름: <code>red</code>, <code>blue</code>, <code>green</code><br/>
                • HEX 코드: <code>#ff0000</code>, <code>#00ff00</code><br/>
                • RGB: <code>rgb(255, 0, 0)</code><br/>
                • RGBA: <code>rgba(255, 0, 0, 0.5)</code>
              </Typography>
            </Alert>
            
            <Alert severity="warning" variant="outlined">
              악성 스크립트나 위험한 태그는 자동으로 제거됩니다.
              이미지는 HTTPS URL 또는 data: URL만 허용됩니다.
            </Alert>
          </Box>
        </AccordionDetails>
      </Accordion>
      
      {/* 미리보기 */}
      {value && (
        <Accordion sx={{ mt: 1 }}>
          <AccordionSummary 
            expandIcon={<ExpandMoreIcon />}
            onClick={() => setShowPreview(!showPreview)}
          >
            <Typography variant="caption">미리보기</Typography>
          </AccordionSummary>
          <AccordionDetails>
            <Paper variant="outlined" sx={{ p: 2, bgcolor: 'grey.50' }}>
              <SafeHTMLRenderer 
                content={value}
                variant="body1"
              />
            </Paper>
          </AccordionDetails>
        </Accordion>
      )}
    </Box>
  );
};

export default HTMLEditorField; 