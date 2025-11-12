import React, { useState, useEffect } from 'react';
import { Box, Typography, Paper, Alert } from '@mui/material';

/**
 * SentenceHighlight component for literacy assessment with clickable sentences
 * 
 * @param {Object} props
 * @param {Object} props.questionData - The question data containing text and instructions
 * @param {Function} props.onAnswerChange - Callback when answer changes
 * @param {boolean} props.disabled - Whether interaction is disabled
 */
const SentenceHighlight = ({ questionData, onAnswerChange, disabled = false }) => {
  // State to track selected sentence indices
  const [selectedSentences, setSelectedSentences] = useState([]);
  // State to store processed sentences
  const [sentences, setSentences] = useState([]);
  // State to track loading errors
  const [error, setError] = useState(null);

  // Process text into sentences on component mount or when questionData changes
  useEffect(() => {
    try {
      if (!questionData) {
        console.error("SentenceHighlight: questionData is undefined or null");
        setError("문항 데이터가 없습니다.");
        return;
      }
      
      console.log("SentenceHighlight received questionData:", {
        has_text_block: !!questionData.text_block,
        has_text_sentences: !!questionData.text_sentences && Array.isArray(questionData.text_sentences),
        has_highlight_instruction: !!questionData.highlight_instruction,
        text_block_length: questionData.text_block ? questionData.text_block.length : 0,
        text_sentences_count: questionData.text_sentences ? questionData.text_sentences.length : 0,
        question_type: questionData.question_type,
        stem: questionData.stem ? questionData.stem.substring(0, 50) + "..." : null
      });

      // Reset error state
      setError(null);

      // Use pre-split sentences if available, otherwise split the text block
      if (questionData.text_sentences && Array.isArray(questionData.text_sentences) && questionData.text_sentences.length > 0) {
        console.log("Using pre-split text_sentences:", questionData.text_sentences.length, "items");
        setSentences(questionData.text_sentences);
      } else if (questionData.text_block) {
        console.log("Splitting text_block of length:", questionData.text_block.length);
        // Simple sentence splitting logic
        const splitSentences = questionData.text_block
          .replace(/([.!?])\s+/g, "$1|")
          .split("|")
          .map(s => s.trim())
          .filter(s => s.length > 0);
        
        if (splitSentences.length === 0) {
          console.warn("Failed to split text_block into sentences properly");
          // Fallback: just use the entire text as one sentence
          setSentences([questionData.text_block]);
        } else {
          console.log("Split text_block into", splitSentences.length, "sentences");
          setSentences(splitSentences);
        }
      } else if (questionData.stem) {
        // Last fallback - use the stem/prompt text
        console.warn("No text_block or text_sentences found, using stem as fallback");
        setSentences([questionData.stem]);
      } else {
        console.error("SentenceHighlight: No text content available");
        setError("문장 내용이 없습니다.");
        setSentences(["문장 내용이 없습니다."]);
      }
    } catch (err) {
      console.error("Error processing SentenceHighlight data:", err);
      setError("문장 처리 중 오류가 발생했습니다: " + err.message);
      setSentences(["오류가 발생했습니다."]);
    }
  }, [questionData]);

  // Update parent component when selections change
  useEffect(() => {
    if (onAnswerChange) {
      onAnswerChange(selectedSentences);
    }
  }, [selectedSentences, onAnswerChange]);

  // Handle sentence click
  const handleSentenceClick = (index) => {
    if (disabled) return;
    
    setSelectedSentences(prev => {
      if (prev.includes(index)) {
        // Remove index if already selected
        return prev.filter(i => i !== index);
      } else {
        // Add index if not selected
        return [...prev, index];
      }
    });
  };

  // Process superscripts in text
  const processSuperscript = (text) => {
    if (!text) return '';
    
    try {
      // Handle format like "text^1" or "text¹"
      return text.replace(/\^(\d+)/g, '<sup>$1</sup>')
                .replace(/([¹²³⁴⁵⁶⁷⁸⁹⁰])/g, '<sup>$1</sup>');
    } catch (err) {
      console.error("Error processing superscript:", err);
      return text; // Return original text if error occurs
    }
  };

  return (
    <Box>
      {/* Display the instruction */}
      <Typography variant="h6" sx={{ mb: 2 }}>
        {questionData?.highlight_instruction || questionData?.stem || "Select the appropriate sentences:"}
      </Typography>

      {/* Display error if any */}
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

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
        {sentences.length > 0 ? (
          sentences.map((sentence, index) => (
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
          ))
        ) : (
          <Typography color="text.secondary">
            표시할 내용이 없습니다.
          </Typography>
        )}
      </Paper>
      
      {/* Display selection count */}
      <Typography variant="body2" sx={{ mt: 2, color: 'text.secondary' }}>
        선택된 문장: {selectedSentences.length}개
      </Typography>
    </Box>
  );
};

export default SentenceHighlight; 