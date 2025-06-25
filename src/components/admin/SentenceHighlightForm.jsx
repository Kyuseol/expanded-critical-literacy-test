import React, { useState, useEffect } from 'react';
import { 
  Box, 
  TextField, 
  Typography, 
  Paper, 
  Button,
  List,
  ListItem,
  ListItemText,
  FormControlLabel,
  Checkbox,
  Divider,
  Grid
} from '@mui/material';

/**
 * SentenceHighlightForm component for administrators to create and edit
 * sentence highlight type questions
 * 
 * @param {Object} props
 * @param {Object} props.questionData - Existing question data (if editing)
 * @param {Function} props.onChange - Callback when form data changes
 */
const SentenceHighlightForm = ({ questionData, onChange }) => {
  // State for form fields
  const [formData, setFormData] = useState({
    highlight_instruction: '',
    text_block: '',
    text_sentences: [],
    correct_sentences: []
  });

  // State for the preview
  const [sentences, setSentences] = useState([]);
  const [selectedSentences, setSelectedSentences] = useState([]);
  
  // State for manual/auto splitting toggle
  const [manualSplitting, setManualSplitting] = useState(false);
  const [manualSentencesText, setManualSentencesText] = useState('');

  // Initialize form with existing data
  useEffect(() => {
    if (questionData) {
      const initialData = {
        highlight_instruction: questionData.highlight_instruction || '',
        text_block: questionData.text_block || '',
        text_sentences: questionData.text_sentences || [],
        correct_sentences: questionData.correct_sentences || []
      };
      
      setFormData(initialData);
      setSelectedSentences(questionData.correct_sentences || []);
      
      // Handle manual vs auto sentences
      if (questionData.text_sentences && questionData.text_sentences.length > 0) {
        setManualSplitting(true);
        setManualSentencesText(questionData.text_sentences.join('\n'));
      }
    }
  }, [questionData]);

  // Update sentences when text block changes or manual sentences change
  useEffect(() => {
    if (manualSplitting) {
      // Use manual sentences
      const manualSentencesList = manualSentencesText
        .split('\n')
        .map(s => s.trim())
        .filter(s => s.length > 0);
      
      setSentences(manualSentencesList);
      setFormData(prev => ({ ...prev, text_sentences: manualSentencesList }));
    } else if (formData.text_block) {
      // Auto-split the text block
      const autoSentences = formData.text_block
        .replace(/([.!?])\s+/g, "$1|")
        .split("|")
        .map(s => s.trim())
        .filter(s => s.length > 0);
      
      setSentences(autoSentences);
      setFormData(prev => ({ ...prev, text_sentences: [] })); // Clear manual sentences
    }
  }, [formData.text_block, manualSplitting, manualSentencesText]);

  // Update parent component when form data changes
  useEffect(() => {
    if (onChange) {
      onChange({
        ...formData,
        correct_sentences: selectedSentences
      });
    }
  }, [formData, selectedSentences, onChange]);

  // Handle form field changes
  const handleInputChange = (field) => (event) => {
    setFormData({
      ...formData,
      [field]: event.target.value
    });
  };

  // Handle manual sentences text area change
  const handleManualSentencesChange = (event) => {
    setManualSentencesText(event.target.value);
  };

  // Handle sentence selection in the preview
  const handleSentenceClick = (index) => {
    setSelectedSentences(prev => {
      if (prev.includes(index)) {
        return prev.filter(i => i !== index);
      } else {
        return [...prev, index].sort((a, b) => a - b);
      }
    });
  };

  // Process superscripts for preview
  const processSuperscript = (text) => {
    return text.replace(/\^(\d+)/g, '<sup>$1</sup>')
              .replace(/([¹²³⁴⁵⁶⁷⁸⁹⁰])/g, '<sup>$1</sup>');
  };
  
  // Toggle between auto and manual sentence splitting
  const handleSplittingModeChange = (event) => {
    setManualSplitting(event.target.checked);
    
    if (event.target.checked && sentences.length > 0) {
      // If switching to manual, initialize with current auto sentences
      setManualSentencesText(sentences.join('\n'));
    }
  };
  
  return (
    <Box>
      <Typography variant="h6" sx={{ mb: 2 }}>
        Sentence Highlight Question Settings
      </Typography>
      
      <TextField
        fullWidth
        label="Highlight Instruction"
        value={formData.highlight_instruction}
        onChange={handleInputChange('highlight_instruction')}
        margin="normal"
        placeholder="Enter instructions for the student (e.g., 'Select all sentences that contain facts')"
      />
      
      <Box sx={{ mt: 3, mb: 2 }}>
        <FormControlLabel
          control={
            <Checkbox 
              checked={manualSplitting}
              onChange={handleSplittingModeChange}
              color="primary"
            />
          }
          label="Manually split sentences"
        />
      </Box>
      
      {!manualSplitting ? (
        <TextField
          fullWidth
          label="Text Block"
          value={formData.text_block}
          onChange={handleInputChange('text_block')}
          margin="normal"
          multiline
          rows={6}
          placeholder="Enter the full text block. Sentences will be automatically split at periods, question marks, and exclamation points."
        />
      ) : (
        <TextField
          fullWidth
          label="Manual Sentences"
          value={manualSentencesText}
          onChange={handleManualSentencesChange}
          margin="normal"
          multiline
          rows={6}
          placeholder="Enter each sentence on a new line."
          helperText="Each line will be treated as a separate, clickable sentence."
        />
      )}
      
      <Divider sx={{ my: 3 }} />
      
      <Typography variant="h6" sx={{ mb: 2 }}>
        Preview & Select Correct Sentences
      </Typography>
      
      <Paper 
        elevation={2}
        sx={{ 
          p: 3, 
          bgcolor: '#f8f9fa',
          mb: 2
        }}
      >
        {sentences.map((sentence, index) => (
          <Box
            component="span"
            key={index}
            onClick={() => handleSentenceClick(index)}
            sx={{
              display: 'inline',
              cursor: 'pointer',
              backgroundColor: selectedSentences.includes(index) ? '#e3f2fd' : 'transparent',
              padding: '2px 1px',
              borderRadius: '3px',
              '&:hover': {
                backgroundColor: selectedSentences.includes(index) ? '#bbdefb' : '#f1f8e9',
              },
              transition: 'background-color 0.2s',
              marginRight: '4px'
            }}
            dangerouslySetInnerHTML={{ __html: processSuperscript(sentence) }}
          />
        ))}
      </Paper>
      
      <Grid container spacing={2} sx={{ mt: 1 }}>
        <Grid item xs={12} md={6}>
          <Typography variant="subtitle1" sx={{ mb: 1 }}>
            Selected Sentences ({selectedSentences.length})
          </Typography>
          
          <Paper sx={{ p: 2, bgcolor: '#f0f7ff' }}>
            <List dense>
              {selectedSentences.length > 0 ? (
                selectedSentences.map(index => (
                  <ListItem key={index}>
                    <ListItemText
                      primary={`${index + 1}. ${sentences[index] || ''}`}
                    />
                  </ListItem>
                ))
              ) : (
                <ListItem>
                  <ListItemText primary="No sentences selected" />
                </ListItem>
              )}
            </List>
          </Paper>
        </Grid>
        
        <Grid item xs={12} md={6}>
          <Typography variant="subtitle1" sx={{ mb: 1 }}>
            Tips
          </Typography>
          
          <Paper sx={{ p: 2, bgcolor: '#fff8e1' }}>
            <List dense>
              <ListItem>
                <ListItemText primary="Click on sentences in the preview area to mark them as correct." />
              </ListItem>
              <ListItem>
                <ListItemText primary="Use superscripts (^1 or ¹) to add numbered references." />
              </ListItem>
              <ListItem>
                <ListItemText primary="If sentences aren't split correctly, use the manual mode." />
              </ListItem>
            </List>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default SentenceHighlightForm; 