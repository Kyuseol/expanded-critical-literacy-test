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
      position: formData.drop_targets.length + 1,
      name: ''  // 빈 문자열로 시작하여 플레이스홀더가 보이도록 함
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

  // Update target name
  const updateTargetName = (index, name) => {
    const updatedTargets = [...formData.drop_targets];
    updatedTargets[index] = {
      ...updatedTargets[index],
      name: name
    };
    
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
        { id: `item_${Date.now()}_1`, content: '인공지능', type: 'text' },
        { id: `item_${Date.now()}_2`, content: '빅데이터', type: 'text' },
        { id: `item_${Date.now()}_3`, content: '클라우드 컴퓨팅', type: 'text' },
      ],
              drop_targets: [
          { id: `target_${Date.now()}_1`, position: 1, name: '신기술' },
          { id: `target_${Date.now()}_2`, position: 2, name: '전통기술' },
          { id: `target_${Date.now()}_3`, position: 3, name: '미분류' },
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
      <Paper elevation={2} sx={{ p: 2, mb: 3 }}>
        <Typography variant="h6" gutterBottom>드롭 위치 설정</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
          드래그한 항목을 놓을 수 있는 영역을 설정합니다. 각 영역에는 의미 있는 이름을 지정하세요.
          <br />
          예: "높음/중간/낮음", "찬성/반대", "장점/단점", "원인/결과" 등
        </Typography>
        <List>
          {formData.drop_targets.sort((a, b) => a.position - b.position).map((target, index) => (
            <ListItem key={target.id} divider sx={{ py: 2 }}>
              <Grid container spacing={2} alignItems="center">
                <Grid item xs={12} sm={1}>
                  <Typography variant="body1" fontWeight="bold" color="primary">
                    위치 {target.position}:
                  </Typography>
                </Grid>
                <Grid item xs={12} sm={4}>
                  <TextField
                    fullWidth
                    label="드롭 영역 이름"
                    value={target.name || ''}
                    onChange={(e) => updateTargetName(index, e.target.value)}
                    placeholder={`영역 이름을 입력하세요 (예: 높음, 찬성, 장점)`}
                    helperText="사용자에게 표시될 영역 이름"
                    size="small"
                    variant="outlined"
                    sx={{
                      '& .MuiOutlinedInput-root': {
                        backgroundColor: 'background.paper'
                      }
                    }}
                    InputProps={{
                      startAdornment: target.name ? null : (
                        <Typography variant="body2" color="text.secondary" sx={{ mr: 1 }}>
                          📍
                        </Typography>
                      )
                    }}
                  />
                </Grid>
                <Grid item xs={12} sm={4}>
                  <FormControl fullWidth size="small">
                    <InputLabel>정답 아이템 (선택)</InputLabel>
                    <Select
                      value={formData.drag_drop_mapping.find(m => m.target_id === target.id)?.item_id || ''}
                      label="정답 아이템 (선택)"
                      onChange={(e) => updateMapping(e.target.value, target.id)}
                    >
                      <MenuItem value=""><em>선택 안함</em></MenuItem>
                      {formData.drag_items.map((item, itemIndex) => (
                        <MenuItem key={item.id} value={item.id}>
                          {item.content || `항목 ${itemIndex + 1}`}
                        </MenuItem>
                      ))}
                    </Select>
                  </FormControl>
                </Grid>
                <Grid item xs={12} sm={3}>
                  <Box sx={{ display: 'flex', justifyContent: 'center', gap: 0.5 }}>
                    <IconButton 
                      onClick={() => moveTarget(index, 'up')} 
                      disabled={index === 0}
                      size="small"
                      title="위로 이동"
                    >
                      <ArrowUpwardIcon />
                    </IconButton>
                    <IconButton 
                      onClick={() => moveTarget(index, 'down')} 
                      disabled={index === formData.drop_targets.length - 1}
                      size="small"
                      title="아래로 이동"
                    >
                      <ArrowDownwardIcon />
                    </IconButton>
                    <IconButton 
                      onClick={() => deleteDropTarget(index)}
                      color="error"
                      size="small"
                      title="삭제"
                    >
                      <DeleteIcon />
                    </IconButton>
                  </Box>
                </Grid>
              </Grid>
              
              {/* 미리보기 */}
              <Grid container spacing={2} sx={{ mt: 1 }}>
                <Grid item xs={12}>
                  <Typography variant="caption" color="text.secondary">
                    미리보기: 
                    <Box component="span" sx={{ 
                      display: 'inline-block',
                      ml: 1,
                      px: 1.5,
                      py: 0.5,
                      border: '1px dashed',
                      borderColor: 'grey.400',
                      borderRadius: 1,
                      backgroundColor: 'grey.50',
                      fontWeight: 'medium'
                    }}>
                      {target.name || '영역 이름을 입력하세요'}
                    </Box>
                  </Typography>
                </Grid>
              </Grid>
            </ListItem>
          ))}
        </List>
        <Button
          startIcon={<AddIcon />}
          onClick={addDropTarget}
          variant="outlined"
          sx={{ 
            mt: 1, 
            py: 1.5,
            border: '2px dashed',
            borderColor: 'primary.light',
            '&:hover': {
              borderColor: 'primary.main',
              backgroundColor: 'primary.lighter'
            }
          }}
          fullWidth
        >
          + 새 드롭 위치 추가
        </Button>
        
        {formData.drop_targets.length === 0 && (
          <Box sx={{ 
            mt: 2, 
            p: 2, 
            backgroundColor: 'info.lighter', 
            borderRadius: 1,
            border: '1px solid',
            borderColor: 'info.light'
          }}>
            <Typography variant="body2" color="info.dark">
              💡 <strong>시작하기:</strong> 위의 버튼을 클릭하여 첫 번째 드롭 영역을 추가하세요.
              <br />
              각 영역에는 "높음/중간/낮음", "찬성/반대" 등과 같은 의미 있는 이름을 지정할 수 있습니다.
            </Typography>
          </Box>
        )}
      </Paper>
      
      {/* Preview Section */}
      {formData.drag_items.length > 0 && formData.drop_targets.length > 0 && (
        <Paper elevation={0} variant="outlined" sx={{ p: 2 }}>
          <Typography variant="subtitle1" gutterBottom>
            📋 드래그 앤 드롭 미리보기
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            사용자가 실제로 보게 될 드롭 영역들의 모습입니다.
          </Typography>
          <Divider sx={{ mb: 2 }} />
          
          <List dense>
            {formData.drop_targets
              .sort((a, b) => a.position - b.position)
              .map(target => {
                const mappedItem = getItemForTarget(target.id);
                return (
                  <ListItem key={target.id} sx={{ py: 1 }}>
                    <Grid container alignItems="center">
                      <Grid item xs={5}>
                        <Typography variant="body2" fontWeight="medium">
                          위치 {target.position}: 
                          <Box component="span" sx={{ 
                            ml: 1,
                            px: 1.5,
                            py: 0.5,
                            backgroundColor: target.name ? 'primary.lighter' : 'grey.100',
                            color: target.name ? 'primary.dark' : 'text.secondary',
                            borderRadius: 1,
                            fontSize: '0.875rem',
                            fontWeight: 'medium'
                          }}>
                            {target.name || '이름 없음'}
                          </Box>
                        </Typography>
                      </Grid>
                      <Grid item xs={1}>
                        <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center' }}>
                          →
                        </Typography>
                      </Grid>
                      <Grid item xs={6}>
                        {mappedItem ? (
                          <Box sx={{ 
                            display: 'flex', 
                            alignItems: 'center',
                            gap: 1
                          }}>
                            <Typography variant="body2" color="success.dark" sx={{ fontWeight: 'medium' }}>
                              ✅ {mappedItem.content}
                            </Typography>
                          </Box>
                        ) : (
                          <Typography variant="body2" color="text.secondary" sx={{ fontStyle: 'italic' }}>
                            ⚪ 정답 아이템 미설정
                          </Typography>
                        )}
                      </Grid>
                    </Grid>
                  </ListItem>
                );
              })}
          </List>
          
          {formData.drop_targets.some(target => !target.name) && (
            <Box sx={{ 
              mt: 2, 
              p: 1.5, 
              backgroundColor: 'warning.lighter', 
              borderRadius: 1,
              border: '1px solid',
              borderColor: 'warning.light'
            }}>
              <Typography variant="body2" color="warning.dark">
                ⚠️ 일부 드롭 영역에 이름이 설정되지 않았습니다. 사용자가 혼란스러워할 수 있습니다.
              </Typography>
            </Box>
          )}
        </Paper>
      )}
    </Box>
  );
};

export default DragDropForm; 