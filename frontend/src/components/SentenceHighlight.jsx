import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Box, Typography, Paper, Alert, Snackbar, Button, Chip } from '@mui/material';

/**
 * SentenceHighlight component for literacy assessment with clickable sentences
 * 
 * @param {Object} props
 * @param {Object} props.questionData - The question data containing text and instructions
 * @param {Function} props.onAnswerChange - Callback when answer changes
 * @param {boolean} props.disabled - Whether interaction is disabled
 */
const SentenceHighlight = ({ questionData, onAnswerChange, disabled = false, currentAnswer }) => {
  // 방어적 문자열 변환 함수 - 컴포넌트 최상단으로 이동
  const safeString = (val) => {
    if (val === null || val === undefined) return '';
    if (typeof val === 'object') {
      // Error objects or other objects - return empty string instead of throwing
      try {
        return JSON.stringify(val);
      } catch (e) {
        console.warn('Failed to stringify object:', e);
        return '';
      }
    }
    return String(val);
  };

  // State to track selected sentence indices
  const [selectedSentences, setSelectedSentences] = useState(new Set());
  // State to store processed sentences
  const [sentences, setSentences] = useState([]);
  // State to track loading errors
  const [error, setError] = useState(null);
  // Ref for debounce timer instead of state to avoid re-renders
  const debounceTimerRef = useRef(null);
  // State for notification
  const [notification, setNotification] = useState({ open: false, message: '', severity: 'info' });
  // Ref to track if content has been processed
  const contentProcessedRef = useRef(false);
  // Ref to prevent first-render empty selection submission
  const initialRenderRef = useRef(true);

  // Helper function to split text into sentences
  const splitIntoSentences = (text) => {
    if (!text || typeof text !== 'string') return [];
    
    // Split by sentence-ending punctuation, keeping the punctuation
    const sentences = text
      .split(/([.!?]+)/)
      .reduce((acc, part, index, array) => {
        if (index % 2 === 0) {
          // Text part
          const nextPart = array[index + 1];
          const sentence = part + (nextPart || '');
          if (sentence.trim().length > 0) {
            acc.push(sentence.trim());
          }
        }
        return acc;
      }, []);
    
    return sentences.filter(s => s.length > 5); // Filter out very short fragments
  };

  // Process text into sentences on component mount or when questionData changes
  useEffect(() => {
    // 1. 상태 초기화
    console.log("🚀 SentenceHighlight: useEffect 시작", questionData);
    setError(null);
    setSentences([]);
    contentProcessedRef.current = false;

    // 2. 데이터 유효성 검사
    if (!questionData) {
      setError("No question data provided");
      return;
    }

    try {
      let textToProcess = null;
      let sourceType = "없음";

      // 3. 텍스트 소스 찾기 (우선순위 순)
      if (questionData.text_block && typeof questionData.text_block === 'string' && questionData.text_block.trim().length > 0) {
        textToProcess = questionData.text_block;
        sourceType = "text_block";
      } else if (Array.isArray(questionData.text_sentences) && questionData.text_sentences.length > 0) {
        // 이미 문장 배열이 있는 경우 바로 설정하고 종료
        console.log(`✅ 텍스트 소스 발견: text_sentences (${questionData.text_sentences.length}개)`);
        setSentences(questionData.text_sentences);
        contentProcessedRef.current = true;
        return; 
      } else if (questionData.ai_response && typeof questionData.ai_response === 'string' && questionData.ai_response.trim().length > 0) {
        textToProcess = questionData.ai_response;
        sourceType = "ai_response";
      } else if (questionData.sources?.[0]?.content && typeof questionData.sources[0].content === 'string' && questionData.sources[0].content.trim().length > 0) {
        textToProcess = questionData.sources[0].content;
        sourceType = "sources[0].content";
      }

      // 4. 찾은 텍스트 처리
      if (textToProcess) {
        console.log(`✅ 텍스트 소스 발견: ${sourceType}`);
        const processedSentences = splitIntoSentences(textToProcess);
        
        if (processedSentences.length > 0) {
          console.log(`🔄 텍스트를 ${processedSentences.length}개 문장으로 분리 완료`);
          setSentences(processedSentences);
          contentProcessedRef.current = true;
        } else {
          console.error(`❌ '${sourceType}'에서 텍스트를 찾았지만, 문장으로 분리할 수 없습니다.`);
          setError("Text content is empty or could not be processed into sentences.");
        }
      } else {
        // 5. 모든 소스 실패 시 에러 처리
        console.error("❌ 모든 소스를 확인했지만, 하이라이트할 유효한 텍스트가 없습니다.");
        setError("No valid text content found for highlighting.");
      }

    } catch (error) {
      console.error("🔥 문장 처리 중 예외 발생:", error);
      setError("An unexpected error occurred while processing text content.");
    }
  }, [questionData]);

  // Initialize selected sentences from current answer
  useEffect(() => {
    if (currentAnswer && Array.isArray(currentAnswer)) {
      setSelectedSentences(new Set(currentAnswer));
    }
  }, [currentAnswer]);

  // Debounced function to send changes to parent
  const debouncedAnswerChange = useCallback((selections) => {
    // Clear any existing timer
    if (debounceTimerRef.current) {
      clearTimeout(debounceTimerRef.current);
    }
    
    // Only send changes if there's an actual change (not first render with empty array)
    if (initialRenderRef.current && selections.length === 0) {
      initialRenderRef.current = false;
      return;
    }
    
    // Set a new timer
    debounceTimerRef.current = setTimeout(() => {
      if (onAnswerChange) {
        try {
          console.log("Sending debounced sentence selections:", selections);
          onAnswerChange(Array.from(selections));
        } catch (err) {
          console.error("Error sending answer change:", err);
          setNotification({
            open: true,
            message: "Failed to save your selections. Your changes are saved locally.",
            severity: "warning"
          });
        }
      }
      debounceTimerRef.current = null;
    }, 500); // 500ms debounce time
  }, [onAnswerChange]); // Only depend on onAnswerChange

  // Update parent component when selections change
  useEffect(() => {
    // Don't send empty selections on first render
    if (!initialRenderRef.current || selectedSentences.size > 0) {
      debouncedAnswerChange(selectedSentences);
    }
    
    // Cleanup timer on unmount
    return () => {
      if (debounceTimerRef.current) {
        clearTimeout(debounceTimerRef.current);
      }
    };
  }, [selectedSentences, debouncedAnswerChange]); // Depend on selectedSentences and debouncedAnswerChange

  // Handle sentence click
  const handleSentenceClick = useCallback((index) => {
    if (disabled) return;
    
    initialRenderRef.current = false; // User has interacted
    
    const newSelected = new Set(selectedSentences);
    if (newSelected.has(index)) {
      newSelected.delete(index);
    } else {
      newSelected.add(index);
    }
    setSelectedSentences(newSelected);
  }, [disabled, selectedSentences]); // Only depend on disabled and selectedSentences

  // Process superscripts in text
  const processSuperscript = useCallback((text) => {
    // Safety check for objects
    if (typeof text === 'object' || text === null || text === undefined) return '';
    
    // 문자열로 변환 후 처리
    const safeText = String(text);
    // Handle format like "text^1" or "text¹"
    return safeText.replace(/\^(\d+)/g, '<sup>$1</sup>')
              .replace(/([¹²³⁴⁵⁶⁷⁸⁹⁰])/g, '<sup>$1</sup>');
  }, []); // No dependencies needed

  // Handle notification close
  const handleNotificationClose = useCallback(() => {
    setNotification(prev => ({ ...prev, open: false }));
  }, []); // No dependencies needed

  // Check for debounce timer status
  const isDebouncing = debounceTimerRef.current !== null;

  if (error) {
    return (
      <Alert severity="error" sx={{ mt: 2 }}>
        {error}
        <Typography variant="body2" sx={{ mt: 1 }}>
          {safeString(questionData?.highlight_instruction) || safeString(questionData?.stem) || "Select the appropriate sentences:"}
        </Typography>
      </Alert>
    );
  }

  if (!contentProcessedRef.current || sentences.length === 0) {
    return (
      <Box sx={{ p: 2 }}>
        <Typography>Loading text content...</Typography>
      </Box>
    );
  }

  return (
    <Box>
      {/* Display the instruction */}
      <Typography variant="h6" sx={{ mb: 2 }}>
        {safeString(questionData?.highlight_instruction) || safeString(questionData?.stem) || "Select the appropriate sentences:"}
      </Typography>

      {/* Text block with clickable sentences */}
      <Paper 
        elevation={2} 
        sx={{ 
          p: 3, 
          maxHeight: '500px', 
          overflowY: 'auto',
          bgcolor: '#f8f9fa'
        }}
      >
        {sentences.map((sentence, index) => (
          <Box
            component="span"
            key={index}
            onClick={() => handleSentenceClick(index)}
            sx={{
              display: 'inline',
              cursor: disabled ? 'default' : 'pointer',
              backgroundColor: selectedSentences.has(index) ? '#e3f2fd' : 'transparent',
              padding: '2px 1px',
              borderRadius: '3px',
              '&:hover': {
                backgroundColor: disabled ? undefined : selectedSentences.has(index) ? '#bbdefb' : '#f1f8e9',
              },
              transition: 'background-color 0.2s',
              marginRight: '4px'
            }}
            dangerouslySetInnerHTML={{ __html: processSuperscript(sentence) }}
          />
        ))}
        
        {sentences.length === 0 && !error && (
          <Typography color="text.secondary">
            No sentences available to highlight
          </Typography>
        )}
      </Paper>
      
      {/* Selection summary */}
      {selectedSentences.size > 0 && (
        <Typography variant="body2" sx={{ mt: 2, fontStyle: 'italic' }}>
          {selectedSentences.size} sentence{selectedSentences.size !== 1 ? 's' : ''} selected
          {isDebouncing ? ' (saving...)' : ''}
        </Typography>
      )}

      {/* Notification for network errors */}
      <Snackbar
        open={notification.open}
        autoHideDuration={6000}
        onClose={handleNotificationClose}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert 
          onClose={handleNotificationClose} 
          severity={notification.severity}
          variant="filled"
          sx={{ width: '100%' }}
        >
          {notification.message}
        </Alert>
      </Snackbar>

      <Box sx={{ display: 'flex', gap: 1, alignItems: 'center', flexWrap: 'wrap' }}>
        <Typography variant="body2" color="text.secondary">
          선택된 문장: {selectedSentences.size}개
        </Typography>
        
        {selectedSentences.size > 0 && (
          <>
            <Button 
              size="small" 
              onClick={() => setSelectedSentences(new Set())}
              variant="outlined"
            >
              선택 초기화
            </Button>
            
            <Box sx={{ display: 'flex', gap: 0.5, flexWrap: 'wrap' }}>
              {Array.from(selectedSentences).map(index => (
                <Chip 
                  key={index}
                  label={`문장 ${index + 1}`}
                  size="small"
                  onDelete={() => handleSentenceClick(index)}
                  color="primary"
                />
              ))}
            </Box>
          </>
        )}
      </Box>
    </Box>
  );
};

// Use React.memo to prevent unnecessary re-renders
export default React.memo(SentenceHighlight); 