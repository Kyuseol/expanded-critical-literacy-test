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
const DragDrop = ({ question, userAnswer, onChange }) => {
  // 드래그 가능한 아이템 리스트
  const [dragItems, setDragItems] = useState([]);
  // 드롭 타겟 리스트
  const [dropTargets, setDropTargets] = useState([]);
  // 각 타겟에 드롭된 아이템 매핑 (사용자 답변)
  const [itemMapping, setItemMapping] = useState({});
  // 오류 상태
  const [error, setError] = useState(null);
  // 사용 중인 기본값 여부 추적
  const [usingDefaults, setUsingDefaults] = useState(false);
  
  // 안전하게 데이터 추출하는 헬퍼 함수
  const safelyExtractData = useCallback((data, fieldName, defaultValue) => {
    if (!data) return defaultValue;
    
    const field = data[fieldName];
    if (Array.isArray(field) && field.length > 0) {
      // 깊은 복사를 통해 참조 문제 방지
      try {
        return JSON.parse(JSON.stringify(field));
      } catch (e) {
        console.error(`${fieldName} 깊은 복사 중 오류:`, e);
        return [...field]; // 단순 얕은 복사로 대체
      }
    }
    
    console.warn(`${fieldName}이(가) 없거나 유효하지 않습니다. 기본값 사용`);
    return defaultValue;
  }, []);

  // 초기 데이터 설정
  useEffect(() => {
    console.log('DragDrop 컴포넌트 마운트, 전달받은 데이터:', question);
    let isUsingDefaults = false;
    
    try {
      // 기본 드래그 아이템 정의
      const defaultItems = [
        { id: 'default_item_1', content: '항목 1', type: 'text' },
        { id: 'default_item_2', content: '항목 2', type: 'text' },
        { id: 'default_item_3', content: '항목 3', type: 'text' },
      ];
      
      // 기본 드롭 타겟 정의
      const defaultTargets = [
        { id: 'default_target_1', position: 1 },
        { id: 'default_target_2', position: 2 },
        { id: 'default_target_3', position: 3 },
      ];

      // 변수 기본값 초기화 (오류 방지)
      let validatedItems = defaultItems;
      let sortedTargets = defaultTargets;

      if (question) {
        // 드래그 아이템 설정 (없으면 기본값 생성)
        const extractedItems = safelyExtractData(question, 'drag_items', defaultItems);
        if (extractedItems === defaultItems) {
          isUsingDefaults = true;
          setError('필요한 드래그 아이템 데이터가 없습니다.');
        }
        
        // 모든 아이템에 ID 있는지 확인하고 없으면 추가
        validatedItems = extractedItems.map((item, index) => {
          if (!item.id) {
            return { ...item, id: `item_${Date.now()}_${index}` };
          }
          return item;
        });
        
        setDragItems(validatedItems);

        // 드롭 타겟 설정 (없으면 기본값 생성)
        const extractedTargets = safelyExtractData(question, 'drop_targets', defaultTargets);
        if (extractedTargets === defaultTargets) {
          isUsingDefaults = true;
          setError('필요한 드롭 타겟 데이터가 없습니다.');
        }
        
        // 모든 타겟에 ID와 position 있는지 확인하고 없으면 추가
        const validatedTargets = extractedTargets.map((target, index) => {
          const updatedTarget = { ...target };
          if (!updatedTarget.id) {
            updatedTarget.id = `target_${Date.now()}_${index}`;
          }
          if (!updatedTarget.position && updatedTarget.position !== 0) {
            updatedTarget.position = index + 1;
          }
          return updatedTarget;
        });
        
        // position 속성으로 정렬
        sortedTargets = [...validatedTargets].sort(
          (a, b) => (a.position || 0) - (b.position || 0)
        );
        setDropTargets(sortedTargets);

        // 매핑 정보 확인 - 여러 형식 지원
        let initialMapping = {};
        
        // 1. 어드민에서 직접 전달한 itemMapping 객체 확인
        if (question.itemMapping && typeof question.itemMapping === 'object') {
          console.log('itemMapping 객체 형식 발견, 직접 사용:', question.itemMapping);
          initialMapping = { ...question.itemMapping };
        }
        // 2. 배열 형태의 drag_drop_mapping 확인 및 변환
        else if (Array.isArray(question.drag_drop_mapping) && question.drag_drop_mapping.length > 0) {
          console.log('배열 형태의 drag_drop_mapping 발견, 변환 중:', question.drag_drop_mapping);
          
          // 배열을 객체로 변환
          question.drag_drop_mapping.forEach(mapping => {
            if (mapping && mapping.target_id && mapping.item_id) {
              initialMapping[mapping.target_id] = mapping.item_id;
            }
          });
        } else {
          console.log('매핑 정보가 없거나 처리할 수 없는 형식입니다. 빈 객체 사용');
        }
        
        // 매핑 정보 설정
        setItemMapping(initialMapping);
      } else {
        console.error('question 객체가 없습니다.');
        setError('문항 데이터가 없습니다.');
        setDragItems(defaultItems);
        setDropTargets(defaultTargets);
        isUsingDefaults = true;
        validatedItems = defaultItems;
        sortedTargets = defaultTargets;
      }
      
      setUsingDefaults(isUsingDefaults);

      // 저장된 사용자 답변이 있으면 복원
      if (userAnswer) {
        try {
          console.log('사용자 답변 복원:', userAnswer);
          const parsedAnswer = typeof userAnswer === 'string' 
            ? JSON.parse(userAnswer) 
            : userAnswer;
          
          // 매핑 데이터 유효성 검증
          if (parsedAnswer && typeof parsedAnswer === 'object') {
            // 현재 타겟과 아이템 ID 목록 구하기
            const targetIds = new Set(sortedTargets.map(target => target.id));
            const itemIds = new Set(validatedItems.map(item => item.id));
            
            // 유효한 ID만 포함하는 필터링된 매핑 생성
            const filteredMapping = {};
            
            for (const [targetId, itemId] of Object.entries(parsedAnswer)) {
              if (targetIds.has(targetId) && itemIds.has(itemId)) {
                filteredMapping[targetId] = itemId;
              }
            }
            
            setItemMapping(filteredMapping);
          } else {
            setItemMapping({});
          }
        } catch (e) {
          console.error('답변 파싱 오류:', e);
          setItemMapping({});
        }
      }
    } catch (e) {
      console.error('DragDrop 컴포넌트 초기화 오류:', e);
      setError('컴포넌트 초기화 중 오류가 발생했습니다: ' + e.message);
      
      // 오류 복구 - 기본값 설정
      const recoveryItems = [
        { id: 'recovery_item_1', content: '복구 항목 1', type: 'text' },
        { id: 'recovery_item_2', content: '복구 항목 2', type: 'text' },
        { id: 'recovery_item_3', content: '복구 항목 3', type: 'text' },
      ];
      
      const recoveryTargets = [
        { id: 'recovery_target_1', position: 1 },
        { id: 'recovery_target_2', position: 2 },
        { id: 'recovery_target_3', position: 3 },
      ];
      
      setDragItems(recoveryItems);
      setDropTargets(recoveryTargets);
      setItemMapping({});
      setUsingDefaults(true);
    }
  }, [question, userAnswer, safelyExtractData]);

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
    const newMapping = { ...itemMapping };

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
    setItemMapping(newMapping);

    // 상위 컴포넌트에 변경 알림
    if (onChange) {
      onChange(newMapping);
    }
  };

  // 드롭 영역에 아이템이 할당되어 있는지 확인
  const getItemForTarget = (targetId) => {
    // 안전한 접근을 위한 체크
    if (!targetId || !itemMapping || typeof itemMapping !== 'object') {
      return null;
    }
    
    const itemId = itemMapping[targetId];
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
    if (!itemId || !itemMapping || typeof itemMapping !== 'object') {
      return false;
    }
    
    return Object.values(itemMapping).includes(itemId);
  };

  // 컴포넌트의 데이터 상태 디버깅 정보
  useEffect(() => {
    console.log('현재 DragDrop 상태:', {
      dragItems,
      dropTargets,
      itemMapping,
      usingDefaults
    });
  }, [dragItems, dropTargets, itemMapping, usingDefaults]);

  return (
    <Box sx={{ width: '100%', mt: 2 }}>
      <Typography variant="h6" component="div" gutterBottom>
        {question?.stem || '다음 항목을 알맞은 위치에 배치하세요.'}
      </Typography>

      {error && (
        <Alert severity="warning" sx={{ mb: 2 }}>
          {error} {usingDefaults ? '- 기본 항목으로 표시됩니다.' : ''}
        </Alert>
      )}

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

          {/* 드롭 타겟 영역 */}
          <Grid item xs={12} sm={6}>
            <Paper variant="outlined" sx={{ p: 2, minHeight: '200px' }}>
              <Typography variant="subtitle1" gutterBottom>
                항목을 드롭할 위치
              </Typography>
              <Divider sx={{ mb: 2 }} />
              <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                {dropTargets.length > 0 ? (
                  dropTargets.map((target) => {
                    const assignedItem = getItemForTarget(target.id);
                    
                    return (
                      <Box key={target.id} sx={{ mb: 2, width: '100%' }}>
                        <Typography variant="body2" color="text.secondary" gutterBottom>
                          위치 {target.position}
                        </Typography>
                        <Droppable droppableId={`target-${target.id}`}>
                          {(provided, snapshot) => (
                            <Paper
                              ref={provided.innerRef}
                              {...provided.droppableProps}
                              variant="outlined"
                              sx={{
                                p: 2,
                                minHeight: '60px',
                                backgroundColor: snapshot.isDraggingOver
                                  ? '#f0f8ff'
                                  : '#fafafa',
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                              }}
                            >
                              {assignedItem ? (
                                <Draggable
                                  draggableId={assignedItem.id}
                                  index={0}
                                >
                                  {(provided, snapshot) => (
                                    <Paper
                                      ref={provided.innerRef}
                                      {...provided.draggableProps}
                                      {...provided.dragHandleProps}
                                      sx={{
                                        p: 2,
                                        width: '100%',
                                        backgroundColor: snapshot.isDragging ? '#f0f0f0' : 'white',
                                        boxShadow: snapshot.isDragging ? 3 : 1,
                                      }}
                                    >
                                      {assignedItem.type === 'image' ? (
                                        <Box
                                          component="img"
                                          src={assignedItem.content}
                                          alt={`Drop item`}
                                          sx={{ maxWidth: '100%', height: 'auto' }}
                                        />
                                      ) : (
                                        <Typography>
                                          {assignedItem.content}
                                        </Typography>
                                      )}
                                    </Paper>
                                  )}
                                </Draggable>
                              ) : (
                                <Typography color="text.secondary">
                                  여기에 항목을 드래그하세요
                                </Typography>
                              )}
                              {provided.placeholder}
                            </Paper>
                          )}
                        </Droppable>
                      </Box>
                    );
                  })
                ) : (
                  <Typography color="text.secondary" sx={{ p: 2, textAlign: 'center' }}>
                    드롭할 위치가 없습니다.
                  </Typography>
                )}
              </Box>
            </Paper>
          </Grid>
        </Grid>
      </DragDropContext>
    </Box>
  );
};

export default DragDrop; 