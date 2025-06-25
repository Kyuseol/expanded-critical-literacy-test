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
  IconButton,
  Divider,
  Grid,
  FormControl,
  InputLabel,
  Select,
  MenuItem
} from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import AddIcon from '@mui/icons-material/Add';
import ArrowUpwardIcon from '@mui/icons-material/ArrowUpward';
import ArrowDownwardIcon from '@mui/icons-material/ArrowDownward';

/**
 * DragDropForm component for administrators to create and edit
 * drag and drop type questions
 * 
 * @param {Object} props
 * @param {Object} props.questionData - Existing question data (if editing)
 * @param {Function} props.onChange - Callback when form data changes
 */
const DragDropForm = ({ questionData, onChange }) => {
  // State for form fields
  const [formData, setFormData] = useState({
    drag_items: [],
    drop_targets: [],
    drag_drop_mapping: []
  });
  // Debug mode for showing detailed information
  const [showDebug, setShowDebug] = useState(false);
  // Validation errors 
  const [validationErrors, setValidationErrors] = useState([]);

  // Initialize form with existing data
  useEffect(() => {
    if (questionData) {
      console.log('DragDropForm 초기화 데이터:', questionData);
      
      const initialData = {
        drag_items: Array.isArray(questionData.drag_items) && questionData.drag_items.length > 0 
          ? questionData.drag_items 
          : [],
        drop_targets: Array.isArray(questionData.drop_targets) && questionData.drop_targets.length > 0 
          ? questionData.drop_targets 
          : [],
        drag_drop_mapping: Array.isArray(questionData.drag_drop_mapping) && questionData.drag_drop_mapping.length > 0 
          ? questionData.drag_drop_mapping 
          : []
      };
      
      // Ensure all items have proper IDs
      if (initialData.drag_items.length > 0) {
        initialData.drag_items = initialData.drag_items.map(item => ({
          ...item,
          id: item.id || `item_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
        }));
      }
      
      if (initialData.drop_targets.length > 0) {
        initialData.drop_targets = initialData.drop_targets.map((target, index) => ({
          ...target,
          id: target.id || `target_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
          position: target.position || index + 1
        }));
      }
      
      setFormData(initialData);
      validateFormData(initialData);
    }
  }, [questionData]);

  // Validate the current form data
  const validateFormData = (data) => {
    const errors = [];
    
    if (!data.drag_items || data.drag_items.length === 0) {
      errors.push("드래그 아이템이 없습니다. 최소 하나 이상 추가하세요.");
    } else {
      // Check for empty content in drag items
      const emptyItems = data.drag_items.filter(item => !item.content || !item.content.trim());
      if (emptyItems.length > 0) {
        errors.push(`${emptyItems.length}개의 드래그 아이템에 내용이 없습니다.`);
      }
    }
    
    if (!data.drop_targets || data.drop_targets.length === 0) {
      errors.push("드롭 위치가 없습니다. 최소 하나 이상 추가하세요.");
    }
    
    setValidationErrors(errors);
    return errors.length === 0;
  };

  // Add a new drag item
  const addDragItem = () => {
    const newItem = {
      id: `item_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      content: '',
      type: 'text'
    };
    
    const updatedItems = [...formData.drag_items, newItem];
    const updatedData = { ...formData, drag_items: updatedItems };
    
    setFormData(updatedData);
    validateFormData(updatedData);
    onChange(updatedData);
  };

  // Update drag item content
  const updateDragItemContent = (index, content) => {
    const updatedItems = [...formData.drag_items];
    updatedItems[index] = {
      ...updatedItems[index],
      content: content
    };
    
    const updatedData = { ...formData, drag_items: updatedItems };
    setFormData(updatedData);
    validateFormData(updatedData);
    onChange(updatedData);
  };

  // Update drag item type
  const updateDragItemType = (index, type) => {
    const updatedItems = [...formData.drag_items];
    updatedItems[index] = {
      ...updatedItems[index],
      type: type
    };
    
    const updatedData = { ...formData, drag_items: updatedItems };
    setFormData(updatedData);
    validateFormData(updatedData);
    onChange(updatedData);
  };

  // Delete a drag item
  const deleteDragItem = (index) => {
    const updatedItems = formData.drag_items.filter((_, i) => i !== index);
    
    // Also remove any mappings that use this item
    const itemId = formData.drag_items[index].id;
    const updatedMappings = formData.drag_drop_mapping.filter(
      mapping => mapping.item_id !== itemId
    );
    
    const updatedData = { 
      ...formData, 
      drag_items: updatedItems,
      drag_drop_mapping: updatedMappings
    };
    
    setFormData(updatedData);
    validateFormData(updatedData);
    onChange(updatedData);
  };

  // Add a new drop target
  const addDropTarget = () => {
    const newTarget = {
      id: `target_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      position: formData.drop_targets.length + 1
    };
    
    const updatedTargets = [...formData.drop_targets, newTarget];
    const updatedData = { ...formData, drop_targets: updatedTargets };
    
    setFormData(updatedData);
    validateFormData(updatedData);
    onChange(updatedData);
  };

  // Update target position
  const updateTargetPosition = (index, position) => {
    const updatedTargets = [...formData.drop_targets];
    updatedTargets[index] = {
      ...updatedTargets[index],
      position: position
    };
    
    // Sort targets by position
    updatedTargets.sort((a, b) => a.position - b.position);
    
    const updatedData = { ...formData, drop_targets: updatedTargets };
    setFormData(updatedData);
    validateFormData(updatedData);
    onChange(updatedData);
  };

  // Move target up/down in order
  const moveTarget = (index, direction) => {
    if (
      (direction === 'up' && index === 0) || 
      (direction === 'down' && index === formData.drop_targets.length - 1)
    ) {
      return; // Cannot move further in that direction
    }
    
    const updatedTargets = [...formData.drop_targets];
    const currentPosition = updatedTargets[index].position;
    const swapIndex = direction === 'up' ? index - 1 : index + 1;
    const swapPosition = updatedTargets[swapIndex].position;
    
    updatedTargets[index] = {
      ...updatedTargets[index],
      position: swapPosition
    };
    updatedTargets[swapIndex] = {
      ...updatedTargets[swapIndex],
      position: currentPosition
    };
    
    // Sort targets by position
    updatedTargets.sort((a, b) => a.position - b.position);
    
    const updatedData = { ...formData, drop_targets: updatedTargets };
    setFormData(updatedData);
    validateFormData(updatedData);
    onChange(updatedData);
  };

  // Delete a drop target
  const deleteDropTarget = (index) => {
    const targetId = formData.drop_targets[index].id;
    let updatedTargets = formData.drop_targets.filter((_, i) => i !== index);
    
    // Reindex positions after deletion
    updatedTargets = updatedTargets.map((target, i) => ({
      ...target,
      position: i + 1
    }));
    
    // Remove any mappings that use this target
    const updatedMappings = formData.drag_drop_mapping.filter(
      mapping => mapping.target_id !== targetId
    );
    
    const updatedData = { 
      ...formData, 
      drop_targets: updatedTargets,
      drag_drop_mapping: updatedMappings
    };
    
    setFormData(updatedData);
    validateFormData(updatedData);
    onChange(updatedData);
  };

  // Update mapping between drag items and drop targets
  const updateMapping = (itemId, targetId) => {
    // First, remove any existing mappings for this target
    const filteredMappings = formData.drag_drop_mapping.filter(
      mapping => mapping.target_id !== targetId
    );
    
    // Add the new mapping
    const newMapping = {
      item_id: itemId,
      target_id: targetId
    };
    
    const updatedMappings = [...filteredMappings, newMapping];
    
    // 추가: 객체 형태의 매핑도 함께 생성
    const itemMapping = {};
    updatedMappings.forEach(mapping => {
      if (mapping.target_id && mapping.item_id) {
        itemMapping[mapping.target_id] = mapping.item_id;
      }
    });
    
    const updatedData = { 
      ...formData, 
      drag_drop_mapping: updatedMappings,
      itemMapping: itemMapping // 객체 형태의 매핑 추가
    };
    
    console.log('Updated mapping data:', updatedData);
    setFormData(updatedData);
    validateFormData(updatedData);
    onChange(updatedData);
  };

  // Find the item mapped to a target
  const getItemForTarget = (targetId) => {
    const mapping = formData.drag_drop_mapping.find(
      m => m.target_id === targetId
    );
    
    if (!mapping) {
      return null;
    }
    
    return formData.drag_items.find(item => item.id === mapping.item_id);
  };

  // Add default sample data
  const addSampleData = () => {
    const sampleData = {
      drag_items: [
        { id: `item_${Date.now()}_1`, content: '샘플 항목 1', type: 'text' },
        { id: `item_${Date.now()}_2`, content: '샘플 항목 2', type: 'text' },
        { id: `item_${Date.now()}_3`, content: '샘플 항목 3', type: 'text' },
      ],
      drop_targets: [
        { id: `target_${Date.now()}_1`, position: 1 },
        { id: `target_${Date.now()}_2`, position: 2 },
        { id: `target_${Date.now()}_3`, position: 3 },
      ],
      drag_drop_mapping: []
    };
    
    setFormData(sampleData);
    validateFormData(sampleData);
    onChange(sampleData);
  };

  return (
    <Box sx={{ mt: 3 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">
          드래그 앤 드롭 문항 설정
        </Typography>
        <Box>
          <Button 
            variant="outlined" 
            color="primary" 
            size="small" 
            onClick={() => setShowDebug(!showDebug)}
            sx={{ mr: 1 }}
          >
            {showDebug ? '디버그 정보 숨기기' : '디버그 정보 보기'}
          </Button>
          <Button 
            variant="contained" 
            color="secondary" 
            size="small" 
            onClick={addSampleData}
          >
            샘플 데이터 추가
          </Button>
        </Box>
      </Box>
      
      {/* Validation Errors */}
      {validationErrors.length > 0 && (
        <Paper 
          elevation={0} 
          variant="outlined"
          sx={{ p: 2, mb: 3, backgroundColor: '#FFF4E5', borderColor: '#FFB74D' }}
        >
          <Typography variant="subtitle2" color="error" gutterBottom>
            다음 문제를 해결해야 합니다:
          </Typography>
          <ul style={{ margin: 0, paddingLeft: '1.5rem' }}>
            {validationErrors.map((error, idx) => (
              <li key={idx}>
                <Typography variant="body2" color="error">
                  {error}
                </Typography>
              </li>
            ))}
          </ul>
        </Paper>
      )}
      
      {/* Debug Information */}
      {showDebug && (
        <Paper elevation={0} variant="outlined" sx={{ p: 2, mb: 3, backgroundColor: '#E3F2FD' }}>
          <Typography variant="subtitle2" gutterBottom>
            디버그 정보
          </Typography>
          <Typography variant="body2" component="pre" sx={{ whiteSpace: 'pre-wrap', fontSize: '0.75rem' }}>
            {JSON.stringify(formData, null, 2)}
          </Typography>
        </Paper>
      )}
      
      {/* Drag Items Section */}
      <Paper elevation={0} variant="outlined" sx={{ p: 2, mb: 3 }}>
        <Typography variant="subtitle1" gutterBottom>
          드래그 아이템 설정
        </Typography>
        <Divider sx={{ mb: 2 }} />
        
        {formData.drag_items.map((item, index) => (
          <Box key={item.id} sx={{ mb: 2, display: 'flex', flexDirection: 'column' }}>
            <Grid container spacing={2} alignItems="center">
              <Grid item xs={8}>
                <TextField
                  fullWidth
                  label={`아이템 ${index + 1} 내용`}
                  value={item.content || ''}
                  onChange={(e) => updateDragItemContent(index, e.target.value)}
                  size="small"
                />
              </Grid>
              <Grid item xs={3}>
                <FormControl fullWidth size="small">
                  <InputLabel>유형</InputLabel>
                  <Select
                    value={item.type || 'text'}
                    label="유형"
                    onChange={(e) => updateDragItemType(index, e.target.value)}
                  >
                    <MenuItem value="text">텍스트</MenuItem>
                    <MenuItem value="image">이미지</MenuItem>
                  </Select>
                </FormControl>
              </Grid>
              <Grid item xs={1}>
                <IconButton onClick={() => deleteDragItem(index)} color="error" size="small">
                  <DeleteIcon />
                </IconButton>
              </Grid>
            </Grid>
          </Box>
        ))}
        
        <Button 
          startIcon={<AddIcon />}
          variant="outlined" 
          onClick={addDragItem}
          size="small"
          fullWidth
          sx={{ mt: 1 }}
        >
          새 드래그 아이템 추가
        </Button>
      </Paper>
      
      {/* Drop Targets Section */}
      <Paper elevation={0} variant="outlined" sx={{ p: 2, mb: 3 }}>
        <Typography variant="subtitle1" gutterBottom>
          드롭 위치 설정
        </Typography>
        <Divider sx={{ mb: 2 }} />
        
        <List sx={{ width: '100%', bgcolor: 'background.paper' }}>
          {formData.drop_targets.sort((a, b) => a.position - b.position).map((target, index) => (
            <ListItem 
              key={target.id} 
              secondaryAction={
                <Box>
                  <IconButton 
                    edge="end" 
                    onClick={() => moveTarget(index, 'up')}
                    disabled={index === 0}
                    size="small"
                  >
                    <ArrowUpwardIcon />
                  </IconButton>
                  <IconButton 
                    edge="end" 
                    onClick={() => moveTarget(index, 'down')}
                    disabled={index === formData.drop_targets.length - 1}
                    size="small"
                  >
                    <ArrowDownwardIcon />
                  </IconButton>
                  <IconButton 
                    edge="end" 
                    onClick={() => deleteDropTarget(index)}
                    color="error"
                    size="small"
                  >
                    <DeleteIcon />
                  </IconButton>
                </Box>
              }
            >
              <ListItemText 
                primary={`위치 ${target.position}: 드롭 영역`}
                secondary={
                  <FormControl fullWidth size="small" sx={{ mt: 1 }}>
                    <InputLabel>정답 아이템</InputLabel>
                    <Select
                      value={(() => {
                        const mapping = formData.drag_drop_mapping.find(
                          m => m.target_id === target.id
                        );
                        return mapping ? mapping.item_id : '';
                      })()}
                      label="정답 아이템"
                      onChange={(e) => updateMapping(e.target.value, target.id)}
                      size="small"
                    >
                      <MenuItem value="">선택 안함</MenuItem>
                      {formData.drag_items.map(item => (
                        <MenuItem key={item.id} value={item.id}>
                          {item.content || `아이템 ${formData.drag_items.indexOf(item) + 1}`}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                }
              />
            </ListItem>
          ))}
          
          <Button 
            startIcon={<AddIcon />}
            variant="outlined" 
            onClick={addDropTarget}
            size="small"
            fullWidth
            sx={{ mt: 1 }}
          >
            새 드롭 위치 추가
          </Button>
        </List>
      </Paper>
      
      {/* Preview Section */}
      {formData.drag_items.length > 0 && formData.drop_targets.length > 0 && (
        <Paper elevation={0} variant="outlined" sx={{ p: 2 }}>
          <Typography variant="subtitle1" gutterBottom>
            매핑 미리보기
          </Typography>
          <Divider sx={{ mb: 2 }} />
          
          <List>
            {formData.drop_targets
              .sort((a, b) => a.position - b.position)
              .map(target => {
                const mappedItem = getItemForTarget(target.id);
                return (
                  <ListItem key={target.id}>
                    <Grid container>
                      <Grid item xs={4}>
                        <Typography variant="body2">
                          위치 {target.position}:
                        </Typography>
                      </Grid>
                      <Grid item xs={8}>
                        {mappedItem ? (
                          <Typography>
                            {mappedItem.content}
                          </Typography>
                        ) : (
                          <Typography color="text.secondary" fontStyle="italic">
                            (아이템 없음)
                          </Typography>
                        )}
                      </Grid>
                    </Grid>
                  </ListItem>
                );
              })}
          </List>
        </Paper>
      )}
    </Box>
  );
};

export default DragDropForm; 