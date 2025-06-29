import React, { useState, useEffect, useCallback } from 'react';
import { 
  Box, 
  Typography, 
  Paper, 
  Grid, 
  Divider,
  Alert
} from '@mui/material';
import { DragDropContext, Droppable, Draggable } from '@hello-pangea/dnd';

// 드래그 앤 드롭 문항 컴포넌트
const DragDrop = ({ question, onAnswerChange, currentAnswer }) => {
  console.log('DragDrop 컴포넌트 렌더링:', { 
    question: question,
    question_type: question?.question_type,
    drag_items: question?.drag_items,
    drop_targets: question?.drop_targets,
    drag_drop_mapping: question?.drag_drop_mapping,
    drag_items_length: question?.drag_items?.length || 0,
    drop_targets_length: question?.drop_targets?.length || 0,
    currentAnswer: currentAnswer
  });

  // 드래그 아이템과 드롭 타겟 목록 설정
  const [dragItems, setDragItems] = useState([]);
  const [dropTargets, setDropTargets] = useState([]);
  const [correctMapping, setCorrectMapping] = useState({});
  const [userMapping, setUserMapping] = useState({});

  // 드래그 상태 관리
  const [draggedItem, setDraggedItem] = useState(null);
  const [draggedFromTarget, setDraggedFromTarget] = useState(null);

  // 초기 데이터 설정
  useEffect(() => {
    console.log('DragDrop useEffect 실행:', {
      question: question,
      drag_items: question?.drag_items,
      drop_targets: question?.drop_targets,
      drag_drop_mapping: question?.drag_drop_mapping
    });
    
    if (question) {
      // 드래그 아이템 설정
      if (question.drag_items && Array.isArray(question.drag_items)) {
        console.log('드래그 아이템 설정:', question.drag_items);
        setDragItems(question.drag_items);
      } else {
        console.warn('드래그 아이템이 없거나 올바르지 않습니다:', question.drag_items);
        setDragItems([]);
      }
      
      // 드롭 타겟 설정
      if (question.drop_targets && Array.isArray(question.drop_targets)) {
        console.log('드롭 타겟 설정:', question.drop_targets);
        const sortedTargets = [...question.drop_targets].sort((a, b) => a.position - b.position);
        setDropTargets(sortedTargets);
      } else {
        console.warn('드롭 타겟이 없거나 올바르지 않습니다:', question.drop_targets);
        setDropTargets([]);
      }
      
      // 정답 매핑 설정
      if (question.drag_drop_mapping && Array.isArray(question.drag_drop_mapping)) {
        console.log('정답 매핑 설정:', question.drag_drop_mapping);
        const mapping = {};
        question.drag_drop_mapping.forEach(map => {
          mapping[map.item_id] = map.target_id;
        });
        setCorrectMapping(mapping);
      } else {
        console.warn('정답 매핑이 없거나 올바르지 않습니다:', question.drag_drop_mapping);
        setCorrectMapping({});
      }
    }
    
    // 기존 답변 복원
    if (currentAnswer && typeof currentAnswer === 'object') {
      console.log('기존 답변 복원:', currentAnswer);
      setUserMapping(currentAnswer);
    } else {
      console.log('기존 답변 없음, 초기화');
      setUserMapping({});
    }
  }, [question, currentAnswer]);

  // 드래그 완료 이벤트 핸들러
  const handleDragEnd = (result) => {
    const { source, destination, draggableId } = result;

    // 유효한 드롭이 아니면 무시
    if (!destination) return;

    console.log('드래그 완료:', { source, destination, draggableId });

    // 드래그된 아이템의 ID
    const itemId = draggableId;

    // 드롭된 타겟의 ID
    const targetId = destination.droppableId;

    // 기존에 매핑 업데이트
    const newMapping = { ...userMapping };

    // 해당 타겟에 이미 아이템이 있는지 확인
    const existingTargetEntries = Object.entries(newMapping).filter(
      ([_, value]) => value === itemId
    );

    // 기존 타겟에서 삭제
    if (existingTargetEntries.length > 0) {
      existingTargetEntries.forEach(([key]) => {
        delete newMapping[key];
      });
    }

    // 새로운 타겟에 아이템 할당
    if (targetId.startsWith('target-')) {
      const actualTargetId = targetId.replace('target-', '');
      newMapping[actualTargetId] = itemId;
    }

    console.log('업데이트된 매핑:', newMapping);

    // 상태 업데이트
    setUserMapping(newMapping);

    // 상위 컴포넌트에 변경 알림
    if (onAnswerChange) {
      onAnswerChange(newMapping);
    }
  };

  // 드롭 영역에 아이템이 할당되어 있는지 확인
  const getItemForTarget = (targetId) => {
    // 안전한 접근을 위한 체크
    if (!targetId || !userMapping || typeof userMapping !== 'object') {
      return null;
    }
    
    const itemId = userMapping[targetId];
    if (!itemId) return null;
    
    // 항목 ID로 드래그 아이템 찾기
    const foundItem = dragItems.find(item => item && item.id === itemId);
    if (!foundItem) {
      console.warn(`ID가 ${itemId}인 아이템을 찾을 수 없습니다.`);
    }
    return foundItem;
  };

  // 특정 아이템이 이미 할당되어 있는지 확인
  const isItemAssigned = (itemId) => {
    // 안전한 접근을 위한 체크
    if (!itemId || !userMapping || typeof userMapping !== 'object') {
      return false;
    }
    
    return Object.values(userMapping).includes(itemId);
  };

  // 컴포넌트의 데이터 상태 디버깅 정보
  useEffect(() => {
    console.log('현재 DragDrop 상태:', {
      dragItems,
      dropTargets,
      userMapping
    });
  }, [dragItems, dropTargets, userMapping]);

  return (
    <Box sx={{ width: '100%', mt: 2 }}>
      <Typography variant="h6" component="div" gutterBottom>
        {question?.stem || '다음 항목을 알맞은 위치에 배치하세요.'}
      </Typography>

      <DragDropContext onDragEnd={handleDragEnd}>
        <Grid container spacing={3}>
          {/* 드래그 가능한 아이템 목록 */}
          <Grid item xs={12} sm={6}>
            <Paper variant="outlined" sx={{ p: 2, minHeight: '200px' }}>
              <Typography variant="subtitle1" gutterBottom>
                드래그할 항목
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <Droppable droppableId="items-list" isDropDisabled={false}>
                {(provided) => (
                  <Box
                    {...provided.droppableProps}
                    ref={provided.innerRef}
                    sx={{ minHeight: '150px' }}
                  >
                    {dragItems.length > 0 ? (
                      dragItems.map((item, index) => {
                        const isAssigned = isItemAssigned(item.id);
                        return (
                          <Draggable
                            key={item.id}
                            draggableId={item.id}
                            index={index}
                            isDragDisabled={isAssigned}
                          >
                            {(provided, snapshot) => (
                              <Paper
                                ref={provided.innerRef}
                                {...provided.draggableProps}
                                {...provided.dragHandleProps}
                                sx={{
                                  p: 2,
                                  mb: 1,
                                  opacity: isAssigned ? 0.5 : 1,
                                  backgroundColor: snapshot.isDragging ? '#f0f0f0' : 'white',
                                  boxShadow: snapshot.isDragging ? 3 : 1,
                                }}
                              >
                                {item.type === 'image' ? (
                                  <Box
                                    component="img"
                                    src={item.content}
                                    alt={`Item ${index}`}
                                    sx={{ maxWidth: '100%', height: 'auto' }}
                                  />
                                ) : (
                                  <Typography>{item.content}</Typography>
                                )}
                              </Paper>
                            )}
                          </Draggable>
                        );
                      })
                    ) : (
                      <Typography color="text.secondary" sx={{ p: 2, textAlign: 'center' }}>
                        드래그할 항목이 없습니다.
                      </Typography>
                    )}
                    {provided.placeholder}
                  </Box>
                )}
              </Droppable>
            </Paper>
          </Grid>

          {/* 드롭 위치 */}
          <Grid item xs={12} sm={6}>
            <Paper variant="outlined" sx={{ p: 2, minHeight: '200px' }}>
              <Typography variant="subtitle1" gutterBottom>
                드롭할 위치
              </Typography>
              <Divider sx={{ mb: 2 }} />
              {dropTargets.map((target, index) => (
                <Droppable key={target.id} droppableId={`target-${target.id}`}>
                  {(provided, snapshot) => (
                    <Box
                      {...provided.droppableProps}
                      ref={provided.innerRef}
                      sx={{
                        p: 2,
                        mb: 2,
                        border: '1px dashed grey',
                        borderRadius: '4px',
                        backgroundColor: snapshot.isDraggingOver ? 'lightblue' : 'inherit',
                        minHeight: '60px',
                      }}
                    >
                      <Typography variant="body2" sx={{ mb: 1, fontWeight: 'bold' }}>
                        {target.name || target.id}
                      </Typography>
                      
                      {(() => {
                        const item = getItemForTarget(target.id);
                        if (item) {
                          return (
                            <Paper
                              elevation={2}
                              sx={{
                                p: 1,
                                textAlign: 'center',
                                userSelect: 'none',
                              }}
                            >
                              <Typography variant="body1">{item.content}</Typography>
                            </Paper>
                          );
                        }
                        return provided.placeholder;
                      })()}
                    </Box>
                  )}
                </Droppable>
              ))}
            </Paper>
          </Grid>
        </Grid>
      </DragDropContext>
    </Box>
  );
};

export default DragDrop; 