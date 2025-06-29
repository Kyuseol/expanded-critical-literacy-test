import React, { useState, useEffect } from 'react';
import {
  Box,
  TextField,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Chip,
  Grid,
  Typography,
  IconButton,
  Divider,
  Paper,
  Tabs,
  Tab,
  Alert
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import DeleteIcon from '@mui/icons-material/Delete';
import SentenceHighlightForm from './SentenceHighlightForm';
import DragDropForm from './DragDropForm';
import OXCheckForm from './OXCheckForm';
import HTMLEditorField from './HTMLEditorField';

const QuestionForm = ({ initialData, onSave, onCancel }) => {
  const [formData, setFormData] = useState({
    title: '',
    prompt: '',
    question_type: 'mcq',
    ai_response: '',
    sources: [
      { title: '', content: '' },
      { title: '', content: '' },
      { title: '', content: '' }
    ],
    sub_questions: [
      {
        stem: '',
        question_type: 'mcq',
        options: ['기사에 사용된 감정적인 언어와 어조', '연구를 수행한 과학자들의 소속 기관과 연구 방법론', '기사가 게재된 웹사이트의 디자인과 인터페이스', '기사 작성자의 소셜 미디어 프로필'],
        correct_answer: '',
        difficulty: 0.5,
        explanation: '',
        highlight_instruction: '',
        text_block: '',
        text_sentences: [],
        correct_sentences: []
      },
      {
        stem: '',
        question_type: 'mcq',
        options: ['', '', '', ''],
        correct_answer: '',
        difficulty: 0.5,
        explanation: '',
        highlight_instruction: '',
        text_block: '',
        text_sentences: [],
        correct_sentences: []
      },
      {
        stem: '',
        question_type: 'mcq',
        options: ['', '', '', ''],
        correct_answer: '',
        difficulty: 0.5,
        explanation: '',
        highlight_instruction: '',
        text_block: '',
        text_sentences: [],
        correct_sentences: []
      },
      {
        stem: '',
        question_type: 'mcq',
        options: ['', '', '', ''],
        correct_answer: '',
        difficulty: 0.5,
        explanation: '',
        highlight_instruction: '',
        text_block: '',
        text_sentences: [],
        correct_sentences: []
      }
    ],
    tags: [],
    drag_items: [],
    drop_targets: [],
    drag_drop_mapping: [],
    ox_statements: [],
    ox_answers: []
  });
  
  const [activeTab, setActiveTab] = useState(0);
  const [newTag, setNewTag] = useState('');
  const [errors, setErrors] = useState({});
  const [activeSubQuestion, setActiveSubQuestion] = useState(0);

  // 초기 데이터 설정
  useEffect(() => {
    if (initialData) {
      console.log('초기 데이터 로드:', initialData);
      try {
        // 중첩 구조 확인 및 디버깅
        console.log('initialData.sub_questions:', initialData.sub_questions);
        
        // sub_questions 데이터 정제 및 보정
        const processedSubQuestions = Array.isArray(initialData.sub_questions) && initialData.sub_questions.length > 0
          ? initialData.sub_questions.map((sq, idx) => {
              // 기본 문항 유형 설정 (없거나 유효하지 않으면 mcq로)
              const questionType = (typeof sq.question_type === 'string' && 
                ['mcq', 'essay', 'drag_drop', 'ox_check', 'sentence_highlight'].includes(sq.question_type))
                ? sq.question_type
                : 'mcq';
              
              // 옵션이 없거나 유효하지 않은 경우 기본값 설정
              const options = Array.isArray(sq.options) && sq.options.length > 0
                ? sq.options
                : ['', '', '', ''];
              
              // 문항 유형별 필수 필드 확인 및 보정
              let typeSpecificFields = {};
              
              switch(questionType) {
                case 'drag_drop':
                  typeSpecificFields = {
                    drag_items: Array.isArray(sq.drag_items) ? sq.drag_items : [],
                    drop_targets: Array.isArray(sq.drop_targets) ? sq.drop_targets : [],
                    drag_drop_mapping: Array.isArray(sq.drag_drop_mapping) ? sq.drag_drop_mapping : []
                  };
                  break;
                  
                case 'ox_check':
                  typeSpecificFields = {
                    ox_statements: Array.isArray(sq.ox_statements) ? sq.ox_statements : [],
                    ox_answers: Array.isArray(sq.ox_answers) ? sq.ox_answers : []
                  };
                  break;
                  
                case 'sentence_highlight':
                  // sentence_highlight 유형인데 필수 필드가 없으면 빈 배열로 초기화
                  // 검증 시 내용이 있는 경우에만 검사하도록 수정됨
                  typeSpecificFields = {
                    highlight_instruction: sq.highlight_instruction || '',
                    text_block: sq.text_block || '',
                    text_sentences: Array.isArray(sq.text_sentences) ? sq.text_sentences : [],
                    correct_sentences: Array.isArray(sq.correct_sentences) ? sq.correct_sentences : []
                  };
                  
                  // sentence_highlight 필수 필드가 없고 내용이 있는 경우 mcq로 변경
                  if (sq.stem && sq.stem.trim() && 
                      ((!sq.text_block || !sq.text_block.trim()) && 
                       (!sq.text_sentences || sq.text_sentences.length === 0) ||
                       (!sq.correct_sentences || sq.correct_sentences.length === 0))) {
                    console.warn(`문항 ${idx+1}은 sentence_highlight 유형이지만 필수 필드가 없어 mcq로 변경`);
                    // mcq로 변경
                    return {
                      ...sq,
                      question_type: 'mcq',
                      options: options,
                      correct_answer: sq.correct_answer || '',
                      // 기본 필드 유지
                      ...typeSpecificFields
                    };
                  }
                  break;
                  
                default: // mcq, essay 등
                  typeSpecificFields = {};
                  break;
              }
              
              // 처리된 문항 데이터 반환
              return {
                ...sq,
                question_type: questionType,
                options: options,
                correct_answer: sq.correct_answer || '',
                difficulty: typeof sq.difficulty === 'number' ? sq.difficulty : 0.5,
                explanation: sq.explanation || '',
                ...typeSpecificFields
              };
            })
          : [
              {
                stem: '',
                question_type: 'mcq',
                options: ['', '', '', ''],
                correct_answer: '',
                difficulty: 0.5,
                explanation: '',
                highlight_instruction: '',
                text_block: '',
                text_sentences: [],
                correct_sentences: []
              },
              {
                stem: '',
                question_type: 'mcq',
                options: ['', '', '', ''],
                correct_answer: '',
                difficulty: 0.5,
                explanation: '',
                highlight_instruction: '',
                text_block: '',
                text_sentences: [],
                correct_sentences: []
              },
              {
                stem: '',
                question_type: 'mcq',
                options: ['', '', '', ''],
                correct_answer: '',
                difficulty: 0.5,
                explanation: '',
                highlight_instruction: '',
                text_block: '',
                text_sentences: [],
                correct_sentences: []
              },
              {
                stem: '',
                question_type: 'mcq',
                options: ['', '', '', ''],
                correct_answer: '',
                difficulty: 0.5,
                explanation: '',
                highlight_instruction: '',
                text_block: '',
                text_sentences: [],
                correct_sentences: []
              }
            ];
        
        // 초기 데이터로 form 상태 설정
        setFormData({
          id: initialData.id,
          title: initialData.title || '',
          prompt: initialData.prompt || '',
          question_type: initialData.question_type || 'mcq',
          ai_response: initialData.ai_response || '',
          sources: Array.isArray(initialData.sources) && initialData.sources.length > 0
            ? initialData.sources
            : [
                { title: '', content: '' },
                { title: '', content: '' },
                { title: '', content: '' }
              ],
          sub_questions: processedSubQuestions,
          tags: Array.isArray(initialData.tags) ? initialData.tags : [],
          drag_items: initialData.drag_items || [],
          drop_targets: initialData.drop_targets || [],
          drag_drop_mapping: initialData.drag_drop_mapping || [],
          ox_statements: initialData.ox_statements || [],
          ox_answers: initialData.ox_answers || []
        });
      } catch (error) {
        console.error('초기 데이터 로드 오류:', error);
        setErrors({ form: '데이터 로드 중 오류가 발생했습니다.' });
      }
    }
  }, [initialData]);

  // 입력 변경 핸들러
  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    
    // 에러 상태 초기화
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  // 출처 변경 핸들러
  const handleSourceChange = (index, field, value) => {
    const newSources = [...formData.sources];
    newSources[index] = {
      ...newSources[index],
      [field]: value
    };
    setFormData(prev => ({
      ...prev,
      sources: newSources
    }));
  };

  // 하위 문항 변경 핸들러
  const handleSubQuestionChange = (index, field, value) => {
    const newSubQuestions = [...formData.sub_questions];
    
    // 문항 유형이 변경되는 경우 해당 유형에 필요한 필드 초기화
    if (field === 'question_type') {
      // 기존 문항 데이터 유지 (stem, explanation 등 공통 필드만)
      const { stem, explanation, difficulty } = newSubQuestions[index];
      
      // 유형별 초기화 필드 설정
      let newQuestion = {
        stem,
        explanation,
        difficulty,
        question_type: value
      };
      
      // 유형별 추가 필드 설정
      switch(value) {
        case 'mcq':
          newQuestion = {
            ...newQuestion,
            options: ['', '', '', ''],
            correct_answer: ''
          };
          break;
        case 'drag_drop':
          newQuestion = {
            ...newQuestion,
            drag_items: [],
            drop_targets: [],
            drag_drop_mapping: []
          };
          break;
        case 'ox_check':
          newQuestion = {
            ...newQuestion,
            ox_statements: [],
            ox_answers: []
          };
          break;
        case 'sentence_highlight':
          newQuestion = {
            ...newQuestion,
            highlight_instruction: '',
            text_block: '',
            text_sentences: [],
            correct_sentences: []
          };
          break;
        case 'essay':
          newQuestion = {
            ...newQuestion,
            correct_answer: ''
          };
          break;
      }
      
      // 새 문항 업데이트
      newSubQuestions[index] = newQuestion;
      console.log(`문항 ${index+1}의 유형이 ${value}(으)로 변경됨, 필드 초기화:`, newQuestion);
    } else {
      // 일반 필드 변경
      newSubQuestions[index] = {
        ...newSubQuestions[index],
        [field]: value
      };
    }
    
    // 상위 문항 유형 업데이트
    if (field === 'question_type') {
      if (value === 'sentence_highlight') {
        console.log('하위 문항이 문장 하이라이트 유형으로 변경됨, 최상위 문항 유형 동기화');
        setFormData(prev => ({
          ...prev,
          question_type: 'sentence_highlight',
          sub_questions: newSubQuestions
        }));
      } else if (value === 'drag_drop') {
        console.log('하위 문항이 드래그 앤 드롭 유형으로 변경됨, 최상위 문항 유형 동기화');
        setFormData(prev => ({
          ...prev,
          question_type: 'drag_drop',
          sub_questions: newSubQuestions
        }));
      } else if (value === 'ox_check') {
        console.log('하위 문항이 OX 체크 유형으로 변경됨, 최상위 문항 유형 동기화');
        setFormData(prev => ({
          ...prev,
          question_type: 'ox_check',
          sub_questions: newSubQuestions
        }));
      } else {
        setFormData(prev => ({
          ...prev,
          sub_questions: newSubQuestions
        }));
      }
    } else {
      setFormData(prev => ({
        ...prev,
        sub_questions: newSubQuestions
      }));
    }
  };

  // 하위 문항 선택지 변경 핸들러
  const handleSubQuestionOptionChange = (subIndex, optionIndex, value) => {
    const newSubQuestions = [...formData.sub_questions];
    const newOptions = [...newSubQuestions[subIndex].options];
    newOptions[optionIndex] = value;
    newSubQuestions[subIndex] = {
      ...newSubQuestions[subIndex],
      options: newOptions
    };
    setFormData(prev => ({
      ...prev,
      sub_questions: newSubQuestions
    }));
  };

  // 하위 문항 선택지 추가
  const handleSubQuestionAddOption = (subIndex) => {
    const newSubQuestions = [...formData.sub_questions];
    newSubQuestions[subIndex] = {
      ...newSubQuestions[subIndex],
      options: [...newSubQuestions[subIndex].options, '']
    };
    setFormData(prev => ({
      ...prev,
      sub_questions: newSubQuestions
    }));
  };

  // 하위 문항 선택지 삭제
  const handleSubQuestionRemoveOption = (subIndex, optionIndex) => {
    const newSubQuestions = [...formData.sub_questions];
    newSubQuestions[subIndex] = {
      ...newSubQuestions[subIndex],
      options: newSubQuestions[subIndex].options.filter((_, i) => i !== optionIndex)
    };
    setFormData(prev => ({
      ...prev,
      sub_questions: newSubQuestions
    }));
  };

  // 태그 추가
  const handleAddTag = () => {
    if (!newTag.trim()) return;
    
    if (!formData.tags.includes(newTag.trim())) {
      setFormData(prev => ({
        ...prev,
        tags: [...prev.tags, newTag.trim()]
      }));
    }
    setNewTag('');
  };

  // 태그 삭제
  const handleDeleteTag = (tagToDelete) => {
    setFormData(prev => ({
      ...prev,
      tags: prev.tags.filter(tag => tag !== tagToDelete)
    }));
  };

  // 탭 변경 핸들러
  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue);
  };

  // 하위 문항 탭 변경 핸들러
  const handleSubQuestionTabChange = (event, newValue) => {
    setActiveSubQuestion(newValue);
    
    // 탭 변경 시 문항 유형 확인 및 보정
    const currentQuestionType = formData.sub_questions[newValue]?.question_type;
    if (!currentQuestionType || currentQuestionType === 'sentence_highlight') {
      // 문항 유형이 없거나 sentence_highlight인 경우 mcq로 변경
      const newSubQuestions = [...formData.sub_questions];
      
      // 내용이 비어있는 경우에만 mcq로 변경 (이미 내용이 있으면 유지)
      if (!newSubQuestions[newValue].stem || !newSubQuestions[newValue].stem.trim()) {
        console.log(`문항 ${newValue+1}의 유형이 없거나 sentence_highlight이며 내용이 비어있어 mcq로 설정`);
        newSubQuestions[newValue] = {
          ...newSubQuestions[newValue],
          question_type: 'mcq'
        };
        
        setFormData(prev => ({
          ...prev,
          sub_questions: newSubQuestions
        }));
      }
    }
  };

  // 폼 데이터 검증 함수
  const validate = () => {
    const errors = {};
    
    // 제목 검증
    if (!formData.title.trim()) {
      errors.title = '제목을 입력하세요';
    }
    
    // 프롬프트 검증
    if (!formData.prompt.trim()) {
      errors.prompt = '문제 프롬프트를 입력해주세요';
    }
    
    // AI 응답 검증
    if (!formData.ai_response.trim()) {
      errors.ai_response = 'AI 응답을 입력해주세요';
    }
    
    // 출처 검증
    let validSourceCount = 0;
    formData.sources.forEach((source, index) => {
      if (source.title.trim() || source.content.trim()) {
        if (!source.title.trim()) {
          errors[`source_title_${index}`] = '출처 제목을 입력해주세요';
        }
        if (!source.content.trim()) {
          errors[`source_content_${index}`] = '출처 내용을 입력해주세요';
        }
        if (source.title.trim() && source.content.trim()) {
          validSourceCount++;
        }
      }
    });
    
    if (validSourceCount === 0) {
      errors.sources = '최소 하나 이상의 출처가 필요합니다';
    }
    
    // 하위 문항 검증
    let validQuestionCount = 0;
    formData.sub_questions.forEach((question, index) => {
      // Debug: 문항 유형 로깅
      console.log(`검증 중: 문항 ${index+1}의 유형:`, question.question_type);
      
      // 문항 내용이 비어있으면 검증 생략
      if (!question.stem.trim()) {
        return; // forEach에서 continue와 같은 역할
      }

      validQuestionCount++;
      
      // 문항 유형별 검증
      switch(question.question_type) {
        case 'mcq':
          // 객관식 문항인 경우 옵션과 정답 검증
          const validOptions = question.options.filter(option => option.trim());
          if (validOptions.length < 2) {
            errors[`subquestion_options_${index}`] = '최소 2개 이상의 보기가 필요합니다';
          }
          
          if (!question.correct_answer.trim()) {
            errors[`subquestion_correct_answer_${index}`] = '정답을 선택해주세요';
          } else if (!question.options.includes(question.correct_answer)) {
            errors[`subquestion_correct_answer_${index}`] = '정답은 보기 중에서 선택해야 합니다';
          }
          break;
          
        case 'sentence_highlight':
          // 문장 하이라이트 검증 - 내용이 있는 경우에만 검증
          if (question.stem.trim() && question.highlight_instruction && question.highlight_instruction.trim()) {
            // 내용과 하이라이트 지시문이 있는 경우에만 검증 진행
            
            // text_block 또는 text_sentences 중 하나는 있어야 함
            if ((!question.text_block || !question.text_block.trim()) && 
                (!question.text_sentences || question.text_sentences.length === 0)) {
              errors[`subquestion_text_${index}`] = '텍스트 블록이나 문장 목록을 입력해주세요';
              console.warn(`문항 ${index+1}에 text_block 또는 text_sentences가 없습니다.`);
            }
            
            // 정답 문장이 하나 이상 선택되어 있어야 함
            if (!question.correct_sentences || question.correct_sentences.length === 0) {
              errors[`subquestion_correct_sentences_${index}`] = '최소 하나 이상의 정답 문장을 선택해주세요';
              console.warn(`문항 ${index+1}에 correct_sentences가 없습니다:`, question.correct_sentences);
            } else {
              console.log(`문항 ${index+1}의 correct_sentences:`, question.correct_sentences);
            }
          } else {
            // 내용이나 지시문이 없는 경우 경고만 출력하고 검증은 통과
            console.warn(`문항 ${index+1}은 sentence_highlight 유형이지만 내용 또는 지시문이 없어 검증을 건너뜁니다.`);
          }
          
          // 최상위 문항과 하위 문항 간의 데이터 동기화 확인
          if (index === 0 && formData.question_type === 'sentence_highlight') {
            if (!formData.highlight_instruction && question.highlight_instruction) {
              console.warn('최상위 문항에 highlight_instruction이 없습니다. 하위 문항에서 복사합니다.');
              // 이 시점에서는 경고만 하고, 실제 저장 시 handleSubmit에서 처리
            }
            if ((!formData.text_block || formData.text_block.trim() === '') && 
                (!formData.text_sentences || formData.text_sentences.length === 0) &&
                (question.text_block || (question.text_sentences && question.text_sentences.length > 0))) {
              console.warn('최상위 문항에 text_block/text_sentences가 없습니다. 하위 문항에서 복사합니다.');
            }
            if ((!formData.correct_sentences || formData.correct_sentences.length === 0) && 
                (question.correct_sentences && question.correct_sentences.length > 0)) {
              console.warn('최상위 문항에 correct_sentences가 없습니다. 하위 문항에서 복사합니다.');
            }
          }
          break;
          
        case 'drag_drop':
          // 드래그 앤 드롭 검증
          if (!question.drag_items || question.drag_items.length === 0) {
            errors[`subquestion_drag_items_${index}`] = '드래그 아이템이 필요합니다';
          }
          
          if (!question.drop_targets || question.drop_targets.length === 0) {
            errors[`subquestion_drop_targets_${index}`] = '드롭 타겟이 필요합니다';
          }
          
          if (!question.drag_drop_mapping || question.drag_drop_mapping.length === 0) {
            errors[`subquestion_drag_drop_mapping_${index}`] = '매핑 정보가 필요합니다';
          }
          break;
          
        case 'ox_check':
          // OX 선택형 검증
          if (!question.ox_statements || question.ox_statements.length === 0) {
            errors[`subquestion_ox_statements_${index}`] = 'OX 진술문이 필요합니다';
          }
          
          if (!question.ox_answers || question.ox_answers.length === 0) {
            errors[`subquestion_ox_answers_${index}`] = 'OX 정답이 필요합니다';
          }
          break;
          
        case 'essay':
          // 서술형 문항은 상세한 검증이 필요하지 않음
          break;
          
        default:
          // 기타 문항 유형 또는 유형이 지정되지 않은 경우 mcq로 변경
          console.warn(`문항 ${index+1}의 유형이 유효하지 않아 mcq로 변경: ${question.question_type}`);
          const newSubQuestions = [...formData.sub_questions];
          newSubQuestions[index] = {
            ...newSubQuestions[index],
            question_type: 'mcq'
          };
          setFormData(prev => ({
            ...prev,
            sub_questions: newSubQuestions
          }));
          break;
      }
    });
    
    if (validQuestionCount === 0) {
      errors.subquestions = '최소 하나 이상의 문항이 필요합니다';
    }
    
    setErrors(errors);
    return Object.keys(errors).length === 0;
  };
  
  // 폼 초기화 함수
  const resetForm = () => {
    setFormData({
      title: '',
      prompt: '',
      question_type: 'mcq',
      ai_response: '',
      sources: [
        { title: '', content: '' },
        { title: '', content: '' },
        { title: '', content: '' }
      ],
      sub_questions: [
        {
          stem: '',
          question_type: 'mcq',
          options: ['기사에 사용된 감정적인 언어와 어조', '연구를 수행한 과학자들의 소속 기관과 연구 방법론', '기사가 게재된 웹사이트의 디자인과 인터페이스', '기사 작성자의 소셜 미디어 프로필'],
          correct_answer: '',
          difficulty: 0.5,
          explanation: '',
          highlight_instruction: '',
          text_block: '',
          text_sentences: [],
          correct_sentences: []
        },
        {
          stem: '',
          question_type: 'mcq',
          options: ['', '', '', ''],
          correct_answer: '',
          difficulty: 0.5,
          explanation: '',
          highlight_instruction: '',
          text_block: '',
          text_sentences: [],
          correct_sentences: []
        },
        {
          stem: '',
          question_type: 'mcq',
          options: ['', '', '', ''],
          correct_answer: '',
          difficulty: 0.5,
          explanation: '',
          highlight_instruction: '',
          text_block: '',
          text_sentences: [],
          correct_sentences: []
        },
        {
          stem: '',
          question_type: 'mcq',
          options: ['', '', '', ''],
          correct_answer: '',
          difficulty: 0.5,
          explanation: '',
          highlight_instruction: '',
          text_block: '',
          text_sentences: [],
          correct_sentences: []
        }
      ],
      tags: [],
      drag_items: [],
      drop_targets: [],
      drag_drop_mapping: [],
      ox_statements: [],
      ox_answers: []
    });
    setErrors({});
    setActiveTab(0);
    setActiveSubQuestion(0);
    setNewTag('');
  };

  // 문항 유형별 전용 폼 업데이트 핸들러
  const handleDragDropFormChange = (dragDropData) => {
    console.log('DragDrop form data received:', dragDropData);
    
    // Update form data with drag and drop specific fields
    setFormData(prevFormData => {
      // Deep copy to prevent reference issues
      const newFormData = JSON.parse(JSON.stringify(prevFormData));
      
      // Ensure required data exists at the form level
      newFormData.drag_items = dragDropData.drag_items || [];
      newFormData.drop_targets = dragDropData.drop_targets || [];
      newFormData.drag_drop_mapping = dragDropData.drag_drop_mapping || [];
      
      // Also update the current sub-question if it's drag_drop type
      if (activeSubQuestion >= 0 && 
          newFormData.sub_questions[activeSubQuestion] && 
          newFormData.sub_questions[activeSubQuestion].question_type === 'drag_drop') {
        
        newFormData.sub_questions[activeSubQuestion].drag_items = dragDropData.drag_items || [];
        newFormData.sub_questions[activeSubQuestion].drop_targets = dragDropData.drop_targets || [];
        newFormData.sub_questions[activeSubQuestion].drag_drop_mapping = dragDropData.drag_drop_mapping || [];
      }
      
      console.log('Updated form data after DragDrop change:', newFormData);
      return newFormData;
    });
  };

  const handleOXCheckFormChange = (oxCheckData) => {
    console.log('OX 체크 데이터 변경:', oxCheckData);
    
    // 현재 선택된 하위 문항에 ox_check 데이터 업데이트
    const newSubQuestions = [...formData.sub_questions];
    newSubQuestions[activeSubQuestion] = {
      ...newSubQuestions[activeSubQuestion],
      ...oxCheckData
    };
    
    // 전체 데이터에도 업데이트 (필요한 경우)
    setFormData(prev => ({
      ...prev,
      ox_statements: oxCheckData.ox_statements,
      ox_answers: oxCheckData.ox_answers,
      sub_questions: newSubQuestions
    }));
  };

  const handleSentenceHighlightFormChange = (highlightData) => {
    console.log('문장 하이라이트 데이터 변경:', highlightData);
    
    // 현재 선택된 하위 문항에 sentence_highlight 데이터 업데이트
    const newSubQuestions = [...formData.sub_questions];
    newSubQuestions[activeSubQuestion] = {
      ...newSubQuestions[activeSubQuestion],
      ...highlightData
    };
    
    // 전체 데이터에도 업데이트 (필요한 경우)
    setFormData(prev => ({
      ...prev,
      highlight_instruction: highlightData.highlight_instruction,
      text_block: highlightData.text_block,
      text_sentences: highlightData.text_sentences,
      correct_sentences: highlightData.correct_sentences,
      sub_questions: newSubQuestions
    }));
  };

  // 저장 버튼 클릭 시 호출되는 함수
  const handleSubmit = async (e) => {
    e.preventDefault();
    console.log('QuestionForm - handleSubmit 호출됨');
    
    // 데이터 검증
    if (!validate()) {
      console.log('폼 검증 실패:', errors);
      alert('필수 항목을 모두 입력해주세요.');
      return;
    }
    
    try {
      // 저장할 데이터 정제
      const finalData = { ...formData };
      
      // 유효한 하위 문항만 처리
      finalData.sub_questions = formData.sub_questions.filter(sq => sq.stem.trim());
      
      // 문항 유형별 필수 데이터 확인
      for (const sq of finalData.sub_questions) {
        if (sq.question_type === 'drag_drop') {
          // Ensure drag_drop specific data is properly included
          if (!Array.isArray(sq.drag_items) || sq.drag_items.length === 0) {
            // Use default if missing
            console.warn(`문항 "${sq.stem}" 드래그 항목 데이터 없음, 기본값 사용`);
            sq.drag_items = [
              { id: 'default_item_1', content: '항목 1', type: 'text' },
              { id: 'default_item_2', content: '항목 2', type: 'text' },
              { id: 'default_item_3', content: '항목 3', type: 'text' },
            ];
          }
          
          if (!Array.isArray(sq.drop_targets) || sq.drop_targets.length === 0) {
            console.warn(`문항 "${sq.stem}" 드롭 위치 데이터 없음, 기본값 사용`);
            sq.drop_targets = [
              { id: 'default_target_1', position: 1, name: '영역 1' },
              { id: 'default_target_2', position: 2, name: '영역 2' },
              { id: 'default_target_3', position: 3, name: '영역 3' },
            ];
          }
          
          // Ensure drag_drop_mapping exists
          if (!Array.isArray(sq.drag_drop_mapping)) {
            sq.drag_drop_mapping = [];
          }
        } else if (sq.question_type === 'ox_check') {
          // Ensure ox_check specific data is properly included
          if (!Array.isArray(sq.ox_statements) || sq.ox_statements.length === 0) {
            console.warn(`문항 "${sq.stem}" OX 진술문 데이터 없음, 기본값 사용`);
            sq.ox_statements = [
              { id: 'default_statement_1', content: '진술문 1' },
              { id: 'default_statement_2', content: '진술문 2' }
            ];
          }
          
          if (!Array.isArray(sq.ox_answers) || sq.ox_answers.length === 0) {
            console.warn(`문항 "${sq.stem}" OX 정답 데이터 없음, 기본값 사용`);
            sq.ox_answers = [
              { statement_id: 'default_statement_1', is_true: true },
              { statement_id: 'default_statement_2', is_true: false }
            ];
          }
        } else if (sq.question_type === 'sentence_highlight') {
          // Ensure sentence_highlight specific data is properly included
          if (!sq.text_block || !sq.text_block.trim()) {
            console.warn(`문항 "${sq.stem}" 텍스트 블록 데이터 없음`);
          }
          
          if (!Array.isArray(sq.text_sentences) || sq.text_sentences.length === 0) {
            console.warn(`문항 "${sq.stem}" 텍스트 문장 데이터 없음`);
          }
          
          if (!Array.isArray(sq.correct_sentences) || sq.correct_sentences.length === 0) {
            console.warn(`문항 "${sq.stem}" 정답 문장 데이터 없음`);
          }
        }
      }
      
      // 최종 문항 유형 결정 (하위 문항 유형 기반)
      const subQuestionTypes = finalData.sub_questions.map(sq => sq.question_type);
      
      if (subQuestionTypes.includes('drag_drop')) {
        finalData.question_type = 'drag_drop';
        
        // Ensure main question also has drag-drop data
        if (!Array.isArray(finalData.drag_items) || finalData.drag_items.length === 0) {
          // Find the first sub-question with drag_drop type and copy its data
          const dragDropSubQ = finalData.sub_questions.find(sq => sq.question_type === 'drag_drop');
          if (dragDropSubQ) {
            finalData.drag_items = dragDropSubQ.drag_items;
            finalData.drop_targets = dragDropSubQ.drop_targets;
            finalData.drag_drop_mapping = dragDropSubQ.drag_drop_mapping;
          }
        }
      } else if (subQuestionTypes.includes('ox_check')) {
        finalData.question_type = 'ox_check';
        
        // Ensure main question also has ox_check data
        if (!Array.isArray(finalData.ox_statements) || finalData.ox_statements.length === 0) {
          // Find the first sub-question with ox_check type and copy its data
          const oxCheckSubQ = finalData.sub_questions.find(sq => sq.question_type === 'ox_check');
          if (oxCheckSubQ) {
            finalData.ox_statements = oxCheckSubQ.ox_statements;
            finalData.ox_answers = oxCheckSubQ.ox_answers;
          }
        }
      } else if (subQuestionTypes.includes('sentence_highlight')) {
        finalData.question_type = 'sentence_highlight';
        
        // Ensure main question also has sentence_highlight data
        if (!finalData.text_block || !finalData.text_block.trim()) {
          // Find the first sub-question with sentence_highlight type and copy its data
          const highlightSubQ = finalData.sub_questions.find(sq => sq.question_type === 'sentence_highlight');
          if (highlightSubQ) {
            finalData.text_block = highlightSubQ.text_block;
            finalData.text_sentences = highlightSubQ.text_sentences;
            finalData.highlight_instruction = highlightSubQ.highlight_instruction;
            finalData.correct_sentences = highlightSubQ.correct_sentences;
          }
        }
      } else {
        finalData.question_type = 'mcq';
      }
      
      // 중복 제거 및 유효하지 않은 필드 정리
      // ... existing code ...
      
      console.log('최종 저장 데이터:', finalData);
      
      // 저장 처리 호출
      onSave(finalData);
    } catch (error) {
      console.error('문항 저장 중 오류 발생:', error);
      alert('문항 저장 중 오류가 발생했습니다.');
    }
  };

  // 취소 버튼 클릭 시 호출되는 함수
  const handleCancel = () => {
    console.log('QuestionForm - 취소 버튼 클릭');
    resetForm();
    onCancel();
  };

  // 샘플 데이터로 채우기
  const fillWithSampleData = () => {
    // 선택된 문항 유형에 맞는 샘플 데이터
    let sampleData = {}; 
    
    if (formData.question_type === 'drag_drop') {
      sampleData = {
        drag_items: [
          { id: "item_1", content: "사과", type: "text" },
          { id: "item_2", content: "바나나", type: "text" },
          { id: "item_3", content: "파인애플", type: "text" }
        ],
        drop_targets: [
          { id: "target_1", position: 1, name: "카테고리 A" },
          { id: "target_2", position: 2, name: "카테고리 B" },
          { id: "target_3", position: 3, name: "카테고리 C" }
        ],
        drag_drop_mapping: [
          { item_id: "item_1", target_id: "target_1" },
          { item_id: "item_2", target_id: "target_2" },
          { item_id: "item_3", target_id: "target_3" }
        ]
      };
    } 
    else if (formData.question_type === 'ox_check') {
      sampleData = {
        ox_statements: [
          { id: "statement_1", content: "지구는 둥글다." },
          { id: "statement_2", content: "태양은 지구 주위를 돈다." },
          { id: "statement_3", content: "물의 화학식은 H2O이다." }
        ],
        ox_answers: [
          { statement_id: "statement_1", is_true: true },
          { statement_id: "statement_2", is_true: false },
          { statement_id: "statement_3", is_true: true }
        ]
      };
    }
    
    setFormData(prev => ({
      ...prev,
      title: '샘플 문항: ' + formData.question_type,
      prompt: '다음 문제를 풀어보세요.',
      ...sampleData
    }));
  };

  // 문항 유형별 폼 렌더링
  const renderQuestionTypeForm = () => {
    const subQuestion = formData.sub_questions[activeSubQuestion];
    
    // Add question type selector at the sub-question level
    return (
      <Box>
        <FormControl fullWidth sx={{ mb: 2 }}>
          <InputLabel>문항 유형</InputLabel>
          <Select
            value={subQuestion.question_type || 'mcq'}
            onChange={(e) => handleSubQuestionChange(activeSubQuestion, 'question_type', e.target.value)}
            label="문항 유형"
          >
            <MenuItem value="mcq">선다형</MenuItem>
            <MenuItem value="essay">서술형</MenuItem>
            <MenuItem value="drag_drop">드래그 앤 드롭형</MenuItem>
            <MenuItem value="ox_check">OX 선택형</MenuItem>
            <MenuItem value="sentence_highlight">문장 하이라이트형</MenuItem>
          </Select>
        </FormControl>

        <HTMLEditorField
          label="문항 내용"
          value={subQuestion.stem}
          onChange={(e) => handleSubQuestionChange(activeSubQuestion, 'stem', e.target.value)}
          rows={2}
          sx={{ mb: 2 }}
          error={!!errors[`subquestion_stem_${activeSubQuestion}`]}
          helperText={errors[`subquestion_stem_${activeSubQuestion}`] || "문항에 표를 포함할 수 있습니다"}
          required
        />

        {/* Display appropriate form based on question type */}
        {subQuestion.question_type === 'mcq' && (
          <Box>
            <Typography variant="subtitle2" gutterBottom>
              선택지
            </Typography>
            {subQuestion.options.map((option, optionIndex) => (
              <Box key={optionIndex} sx={{ display: 'flex', mb: 1 }}>
                <TextField
                  fullWidth
                  label={`선택지 ${optionIndex + 1}`}
                  value={option}
                  onChange={(e) => handleSubQuestionOptionChange(activeSubQuestion, optionIndex, e.target.value)}
                  sx={{ mr: 1 }}
                />
                <IconButton 
                  color="error" 
                  onClick={() => handleSubQuestionRemoveOption(activeSubQuestion, optionIndex)}
                  disabled={subQuestion.options.length <= 2}
                >
                  <DeleteIcon />
                </IconButton>
              </Box>
            ))}
            <Button
              variant="outlined"
              startIcon={<AddIcon />}
              onClick={() => handleSubQuestionAddOption(activeSubQuestion)}
              sx={{ mb: 2 }}
            >
              선택지 추가
            </Button>

            <FormControl fullWidth sx={{ mt: 2 }}>
              <InputLabel>정답</InputLabel>
              <Select
                value={subQuestion.correct_answer || ''}
                onChange={(e) => handleSubQuestionChange(activeSubQuestion, 'correct_answer', e.target.value)}
                label="정답"
              >
                {subQuestion.options.map((option, optionIndex) => (
                  <MenuItem key={optionIndex} value={option} disabled={!option.trim()}>
                    {option.trim() ? option : `선택지 ${optionIndex + 1} (비어있음)`}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            <TextField
              fullWidth
              label="설명"
              value={subQuestion.explanation || ''}
              onChange={(e) => handleSubQuestionChange(activeSubQuestion, 'explanation', e.target.value)}
              multiline
              rows={2}
              sx={{ mt: 2 }}
            />
          </Box>
        )}

        {subQuestion.question_type === 'drag_drop' && (
          <DragDropForm 
            questionData={subQuestion}
            onChange={handleDragDropFormChange} 
          />
        )}

        {subQuestion.question_type === 'ox_check' && (
          <OXCheckForm 
            questionData={subQuestion}
            onChange={handleOXCheckFormChange} 
          />
        )}

        {subQuestion.question_type === 'sentence_highlight' && (
          <SentenceHighlightForm 
            questionData={subQuestion} 
            onChange={(data) => handleSentenceHighlightFormChange(data)} 
          />
        )}

        {subQuestion.question_type === 'essay' && (
          <Box>
            <TextField
              fullWidth
              label="예시 답안"
              value={subQuestion.correct_answer || ''}
              onChange={(e) => handleSubQuestionChange(activeSubQuestion, 'correct_answer', e.target.value)}
              multiline
              rows={3}
              sx={{ mt: 2 }}
            />
            <TextField
              fullWidth
              label="설명"
              value={subQuestion.explanation || ''}
              onChange={(e) => handleSubQuestionChange(activeSubQuestion, 'explanation', e.target.value)}
              multiline
              rows={2}
              sx={{ mt: 2 }}
            />
          </Box>
        )}
      </Box>
    );
  };

  return (
    <Box component="form" onSubmit={handleSubmit} sx={{ mt: 1 }}>
      {/* 샘플 데이터 채우기 버튼 */}
      <Button 
        variant="outlined" 
        color="secondary" 
        onClick={fillWithSampleData}
        sx={{ mb: 2 }}
      >
        샘플 데이터로 채우기
      </Button>
      
      <Grid container spacing={2}>
        <Grid item xs={12}>
          <TextField
            fullWidth
            label="문항 세트 제목"
            name="title"
            value={formData.title}
            onChange={handleChange}
            error={!!errors.title}
            helperText={errors.title}
            required
          />
        </Grid>
        
        <Grid item xs={12}>
          <TextField
            fullWidth
            label="문제 프롬프트"
            name="prompt"
            value={formData.prompt}
            onChange={handleChange}
            multiline
            rows={2}
            error={!!errors.prompt}
            helperText={errors.prompt}
            required
          />
        </Grid>
        
        <Grid item xs={12}>
          <Paper sx={{ width: '100%', mb: 2 }}>
            <Tabs
              value={activeTab}
              onChange={handleTabChange}
              indicatorColor="primary"
              textColor="primary"
              centered
            >
              <Tab label="답변" />
              <Tab label="출처" />
              <Tab label="문항" />
            </Tabs>
            <Box sx={{ p: 2 }}>
              {activeTab === 0 && (
                <HTMLEditorField
                  label="AI 응답"
                  value={formData.ai_response}
                  onChange={handleChange}
                  name="ai_response"
                  rows={8}
                  error={!!errors.ai_response}
                  helperText={errors.ai_response || "이미지와 표를 포함할 수 있습니다. HTML 태그 사용 가능"}
                  required
                />
              )}
              
              {activeTab === 1 && (
                <Grid container spacing={2}>
                  {formData.sources.map((source, index) => (
                    <Grid item xs={12} key={index}>
                      <Paper elevation={1} sx={{ p: 2, mb: 2 }}>
                        <Typography variant="subtitle1" gutterBottom>
                          출처 {index + 1}
                        </Typography>
                        <TextField
                          fullWidth
                          label={`출처 ${index + 1} 제목`}
                          value={source.title}
                          onChange={(e) => handleSourceChange(index, 'title', e.target.value)}
                          error={!!errors[`source_title_${index}`]}
                          helperText={errors[`source_title_${index}`]}
                          sx={{ mb: 2 }}
                          required
                        />
                        <HTMLEditorField
                          label={`출처 ${index + 1} 내용`}
                          value={source.content}
                          onChange={(e) => handleSourceChange(index, 'content', e.target.value)}
                          rows={5}
                          error={!!errors[`source_content_${index}`]}
                          helperText={errors[`source_content_${index}`] || "이미지와 표를 포함할 수 있습니다"}
                          required
                        />
                      </Paper>
                    </Grid>
                  ))}
                  
                  {/* 출처가 3개 미만일 경우 추가 버튼 표시 */}
                  {formData.sources.length < 3 && (
                    <Grid item xs={12}>
                      <Button 
                        variant="outlined" 
                        startIcon={<AddIcon />}
                        onClick={() => {
                          const newSources = [...formData.sources, { title: '', content: '' }];
                          setFormData(prev => ({ ...prev, sources: newSources }));
                        }}
                        fullWidth
                      >
                        출처 추가
                      </Button>
                    </Grid>
                  )}
                </Grid>
              )}
              
              {activeTab === 2 && (
                <Box>
                  <Paper elevation={1} sx={{ mb: 2 }}>
                    <Tabs
                      value={activeSubQuestion}
                      onChange={handleSubQuestionTabChange}
                      indicatorColor="secondary"
                      textColor="secondary"
                      variant="fullWidth"
                    >
                      <Tab label="문항 1" />
                      <Tab label="문항 2" />
                      <Tab label="문항 3" />
                      <Tab label="문항 4" />
                    </Tabs>
                    
                    <Box sx={{ p: 2 }}>
                      {renderQuestionTypeForm()}
                    </Box>
                  </Paper>
                </Box>
              )}
            </Box>
          </Paper>
        </Grid>
        
        <Grid item xs={12}>
          <Typography variant="subtitle1" gutterBottom>
            태그
          </Typography>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
            <TextField
              fullWidth
              label="태그 추가"
              value={newTag}
              onChange={(e) => setNewTag(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleAddTag()}
              sx={{ mr: 1 }}
            />
            <Button variant="outlined" onClick={handleAddTag}>
              추가
            </Button>
          </Box>
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
            {formData.tags.map((tag, index) => (
              <Chip
                key={index}
                label={tag}
                onDelete={() => handleDeleteTag(tag)}
              />
            ))}
          </Box>
        </Grid>
      </Grid>
      
      <Box sx={{ mt: 3, display: 'flex', justifyContent: 'flex-end' }}>
        <Button onClick={handleCancel} sx={{ mr: 1 }}>
          취소
        </Button>
        <Button type="submit" variant="contained" color="primary">
          저장
        </Button>
      </Box>
      
      {/* 폼 전체 에러 표시 */}
      {errors.submit && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {errors.submit}
        </Alert>
      )}
      
      {errors.sources && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {errors.sources}
        </Alert>
      )}
    </Box>
  );
};

export default QuestionForm; 