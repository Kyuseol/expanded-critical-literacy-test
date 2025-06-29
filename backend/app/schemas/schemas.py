from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime

# 사용자 스키마
class UserBase(BaseModel):
    student_id: str
    name: str

class UserCreate(UserBase):
    pass

class UserResponse(UserBase):
    id: int
    is_admin: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True

# 소스 (출처) 스키마
class Source(BaseModel):
    title: str = ""
    content: str = ""
    source_type: str = "text"

# 하위 문항 스키마
class SubQuestion(BaseModel):
    stem: str = ""
    question_type: str = "mcq"
    options: List[str] = []
    correct_answer: str = ""
    difficulty: float = 0.5
    explanation: Optional[str] = None

# 드래그 앤 드롭 관련 스키마
class DragItem(BaseModel):
    id: str
    content: str
    type: str = "text"  # "text" 또는 "image"

class DropTarget(BaseModel):
    id: str
    position: int
    name: Optional[str] = None  # 드롭 영역의 이름 (예: "정답 위치 1", "카테고리 A" 등)

class DragDropMapping(BaseModel):
    item_id: str
    target_id: str

# OX 체크형 관련 스키마
class OXStatement(BaseModel):
    id: str
    content: str

class OXAnswer(BaseModel):
    statement_id: str
    is_o: Optional[bool] = None  # 하위 호환성을 위해 유지
    is_true: Optional[bool] = None  # 새로운 필드명
    
    def __init__(self, **data):
        # is_true가 있으면 is_o에도 설정 (하위 호환성)
        if 'is_true' in data and 'is_o' not in data:
            data['is_o'] = data['is_true']
        elif 'is_o' in data and 'is_true' not in data:
            data['is_true'] = data['is_o']
        
        # 둘 다 없으면 기본값 설정
        if 'is_o' not in data and 'is_true' not in data:
            data['is_o'] = True
            data['is_true'] = True
            
        super().__init__(**data)
    
    @property
    def answer_value(self) -> bool:
        """호환성을 위한 답변 값 반환"""
        return self.is_true if self.is_true is not None else (self.is_o if self.is_o is not None else True)

# 문장 하이라이트 관련 스키마
class TextSentence(BaseModel):
    id: str
    content: str
    index: int

# 문항 스키마
class QuestionBase(BaseModel):
    title: str
    stem: str
    question_type: str = "mcq"  # Default value
    difficulty: float = Field(default=0.5, ge=0.0, le=1.0)
    tags: List[str] = []
    explanation: Optional[str] = None
    ai_response: Optional[str] = None  # Add for frontend compatibility
    sources: Optional[List[Source]] = None  # 출처 리스트
    sub_questions: Optional[List[SubQuestion]] = None  # 하위 문항 리스트

class QuestionCreate(QuestionBase):
    options: Optional[List[str]] = None
    correct_answer: str = ""  # Default empty string
    
    # 드래그 앤 드롭 관련 필드
    drag_items: Optional[List[DragItem]] = None
    drop_targets: Optional[List[DropTarget]] = None
    drag_drop_mapping: Optional[List[DragDropMapping]] = None
    
    # OX 체크형 관련 필드
    ox_statements: Optional[List[OXStatement]] = None
    ox_answers: Optional[Union[List[bool], List[OXAnswer]]] = None
    
    # 문장 하이라이트 관련 필드
    text_block: Optional[str] = None
    text_sentences: Optional[List[str]] = None  # TextSentence 객체 리스트에서 문자열 리스트로 변경
    highlight_instruction: Optional[str] = None
    correct_sentences: Optional[List[str]] = None

class QuestionUpdate(QuestionBase):
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    title: Optional[str] = None
    stem: Optional[str] = None
    question_type: Optional[str] = None
    difficulty: Optional[float] = None
    tags: Optional[List[str]] = None
    
    # 드래그 앤 드롭 관련 필드
    drag_items: Optional[List[DragItem]] = None
    drop_targets: Optional[List[DropTarget]] = None
    drag_drop_mapping: Optional[List[DragDropMapping]] = None
    
    # OX 체크형 관련 필드
    ox_statements: Optional[List[OXStatement]] = None
    ox_answers: Optional[Union[List[bool], List[OXAnswer]]] = None
    
    # 문장 하이라이트 관련 필드
    text_block: Optional[str] = None
    text_sentences: Optional[List[str]] = None  # TextSentence 객체 리스트에서 문자열 리스트로 변경
    highlight_instruction: Optional[str] = None
    correct_sentences: Optional[List[str]] = None

class QuestionResponse(QuestionBase):
    id: Union[int, str]
    options: Optional[Union[List[str], str]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    sub_questions: Optional[List[SubQuestion]] = None
    sources: Optional[List[Source]] = None
    
    # 드래그 앤 드롭 관련 필드
    drag_items: Optional[List[DragItem]] = None
    drop_targets: Optional[List[DropTarget]] = None
    drag_drop_mapping: Optional[List[DragDropMapping]] = None
    
    # OX 체크형 관련 필드
    ox_statements: Optional[List[OXStatement]] = None
    ox_answers: Optional[Union[List[bool], List[OXAnswer]]] = None
    
    # 문장 하이라이트 관련 필드
    text_block: Optional[str] = None
    text_sentences: Optional[List[str]] = None
    highlight_instruction: Optional[str] = None
    
    class Config:
        from_attributes = True

# 개별 문항 응답을 위한 새로운 스키마
class IndividualQuestionResponse(QuestionResponse):
    id: str  # 명시적으로 str로 지정
    original_id: Optional[int] = None
    sub_question_index: Optional[int] = None
    correct_answer: Optional[str] = None
    
    # 드래그 앤 드롭 관련 필드
    drag_items: Optional[List[DragItem]] = None
    drop_targets: Optional[List[DropTarget]] = None
    drag_drop_mapping: Optional[List[DragDropMapping]] = None
    
    # OX 체크형 관련 필드
    ox_statements: Optional[List[OXStatement]] = None
    ox_answers: Optional[Union[List[bool], List[OXAnswer]]] = None

class QuestionWithAnswer(QuestionResponse):
    correct_answer: str
    
    # 드래그 앤 드롭 관련 정답 필드
    drag_drop_mapping: Optional[List[DragDropMapping]] = None
    
    # OX 체크형 관련 정답 필드
    ox_answers: Optional[Union[List[bool], List[OXAnswer]]] = None
    
    # 문장 하이라이트 관련 정답 필드
    correct_sentences: Optional[List[str]] = None

# 답변 스키마
class AnswerBase(BaseModel):
    question_id: int
    user_answer: str  # JSON 형식이 포함될 수 있음

class AnswerCreate(AnswerBase):
    pass

class AnswerUpdate(BaseModel):
    user_answer: str  # JSON 형식이 포함될 수 있음

class AnswerResponse(AnswerBase):
    id: int
    is_correct: Optional[bool] = None
    score: Optional[float] = None
    submitted_at: datetime
    
    class Config:
        from_attributes = True

# 평가 스키마
class AssessmentBase(BaseModel):
    user_id: int

class AssessmentCreate(AssessmentBase):
    pass

class AssessmentResponse(AssessmentBase):
    id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    total_score: Optional[float] = None
    is_completed: bool
    
    class Config:
        from_attributes = True

# 제출 스키마
class SubmitAnswer(BaseModel):
    question_id: int
    user_answer: str  # JSON 형식이 포함될 수 있음

class SubmitAssessment(BaseModel):
    answers: List[SubmitAnswer]

# 결과 스키마
class QuestionResult(BaseModel):
    question_id: int
    is_correct: bool
    score: float
    correct_answer: str
    explanation: Optional[str] = None

class AssessmentResult(BaseModel):
    total_score: float
    max_score: float
    question_results: List[QuestionResult]
    feedback: str

# 인증 스키마
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    student_id: Optional[str] = None
    is_admin: bool = False

# 통계 스키마
class QuestionStat(BaseModel):
    question_id: int
    title: str
    correct_rate: float
    attempt_count: int

class UserStat(BaseModel):
    user_id: int
    student_id: str
    name: str
    average_score: float
    assessments_count: int 