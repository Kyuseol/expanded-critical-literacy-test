import React, { useState, useEffect, useCallback, useRef } from 'react';
import { Box, Typography, Paper, Alert, Snackbar } from '@mui/material';

/**
 * SentenceHighlight component for literacy assessment with clickable sentences
 * 
 * @param {Object} props
 * @param {Object} props.questionData - The question data containing text and instructions
 * @param {Function} props.onAnswerChange - Callback when answer changes
 * @param {boolean} props.disabled - Whether interaction is disabled
 */
const SentenceHighlight = ({ questionData, onAnswerChange, disabled = false }) => {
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
  const [selectedSentences, setSelectedSentences] = useState([]);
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

  // Process text into sentences on component mount or when questionData changes
  useEffect(() => {
    console.log("SentenceHighlight received questionData:", questionData);
    
    if (!questionData) {
      setError("No question data provided");
      contentProcessedRef.current = false;
      return;
    }

    try {
      // Text validation helper
      const hasValidText = (data) => {
        return (Array.isArray(data.text_sentences) && data.text_sentences.length > 0) || 
               (data.text_block && typeof data.text_block === 'string' && data.text_block.trim().length > 0);
      };

      // Check if questionData has valid text content
      if (!hasValidText(questionData)) {
        console.error("No valid text content found for highlighting");
        setError("No valid text content found for highlighting");
        contentProcessedRef.current = false;
        return;
      }

      // Check if questionData is valid and if we have already processed this content
      const dataHash = JSON.stringify(questionData);
      
      // If content has been processed and hasn't changed, don't process again
      if (contentProcessedRef.current && dataHash === contentProcessedRef.current) {
        return;
      }

      // Use pre-split sentences if available, otherwise split the text block
      if (Array.isArray(questionData.text_sentences) && questionData.text_sentences.length > 0) {
        console.log("Using pre-split sentences:", questionData.text_sentences);
        setSentences(questionData.text_sentences.map(safeString));
        contentProcessedRef.current = dataHash;
      } else if (questionData.text_block) {
        console.log("Splitting text_block:", questionData.text_block);
        const textBlock = safeString(questionData.text_block);
        // Simple sentence splitting logic
        const splitSentences = textBlock
          .replace(/([.!?])\s+/g, "$1|")
          .replace(/([.!?])([^\s|])/g, "$1|$2")
          .split("|")
          .map(s => s.trim())
          .filter(s => s.length > 0);
        
        // If no sentences were found, use the entire text as one sentence
        const finalSentences = splitSentences.length > 0 ? splitSentences : [textBlock.trim()];
        
        console.log("Generated sentences:", finalSentences);
        setSentences(finalSentences);
        contentProcessedRef.current = dataHash;
      } else {
        console.warn("No text_sentences or text_block found in questionData");
        setError("No valid text content found for highlighting");
        contentProcessedRef.current = false;
      }
    } catch (err) {
      console.error("Error processing sentence data:", err);
      setError("Error processing text content: " + safeString(err));
    }
    
    // Reset selections when question data changes
    setSelectedSentences([]);
    initialRenderRef.current = true;
  }, [questionData]);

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
          onAnswerChange(selections);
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
    if (!initialRenderRef.current || selectedSentences.length > 0) {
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
    
    setSelectedSentences(prev => {
      if (prev.includes(index)) {
        // Remove index if already selected
        return prev.filter(i => i !== index);
      } else {
        // Add index if not selected
        return [...prev, index];
      }
    });
  }, [disabled]); // Only depend on disabled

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

  return (
    <Box>
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}
      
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
              backgroundColor: selectedSentences.includes(index) ? '#e3f2fd' : 'transparent',
              padding: '2px 1px',
              borderRadius: '3px',
              '&:hover': {
                backgroundColor: disabled ? undefined : selectedSentences.includes(index) ? '#bbdefb' : '#f1f8e9',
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
      {selectedSentences.length > 0 && (
        <Typography variant="body2" sx={{ mt: 2, fontStyle: 'italic' }}>
          {selectedSentences.length} sentence{selectedSentences.length !== 1 ? 's' : ''} selected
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
    </Box>
  );
};

// Use React.memo to prevent unnecessary re-renders
export default React.memo(SentenceHighlight); 