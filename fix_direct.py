import os
import shutil

def fix_models_directly():
    # Backup the models.py file
    models_path = "./backend/app/models/models.py"
    backup_path = "./backend/app/models/models.py.fixed.backup"
    
    if os.path.exists(models_path):
        print(f"Backing up models.py to {backup_path}")
        shutil.copy2(models_path, backup_path)
    else:
        print(f"Error: {models_path} not found!")
        return

    # Create the complete fixed file content
    fixed_content = """from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, Float, DateTime, JSON, TypeDecorator
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import json
from sqlalchemy.ext.mutable import MutableDict, MutableList
from typing import List as PyList, Dict, Any, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Custom JSON type that ensures proper serialization/deserialization
class JSONType(TypeDecorator):
    impl = JSON
    
    def process_bind_param(self, value, dialect):
        """Convert Python objects to JSON string when saving to DB"""
        if value is not None:
            try:
                # If it's already a JSON string, don't double-encode
                if isinstance(value, str):
                    try:
                        # Check if it's valid JSON and leave it as is
                        json.loads(value)
                        return value
                    except (ValueError, TypeError):
                        # Invalid JSON string, try to encode it
                        return json.dumps(value)
                else:
                    # Python object, serialize to JSON
                    return json.dumps(value)
            except Exception as e:
                logger.error(f"Error serializing value to JSON: {e}, value: {value}")
                # Return empty list as last resort
                return json.dumps([])
        return value
        
    def process_result_value(self, value, dialect):
        """Convert DB JSON string to Python object when loading from DB"""
        if value is not None:
            try:
                # If it's already a Python object (like a list), return it
                if not isinstance(value, str):
                    return value
                # Otherwise, parse the JSON string
                parsed_value = json.loads(value)
                return parsed_value
            except (ValueError, TypeError) as e:
                logger.error(f"Error deserializing JSON: {e}, value: {value}")
                # Return empty list for invalid JSON
                return []
        return value

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 관계 설정
    assessments = relationship("Assessment", back_populates="user")

class Question(Base):
    __tablename__ = "questions"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200))
    stem = Column(Text)  # 문제 지문
    options = Column(JSONType, nullable=True)  # 선다형 문항의 보기
    question_type = Column(String(50))  # 'mcq', 'essay', 'sentence_selection', 'drag_drop', 'ox_check', 'sentence_highlight'
    correct_answer = Column(Text)  # 정답
    difficulty = Column(Float)  # 난이도 (0.0 ~ 1.0)
    tags = Column(JSONType)  # 태그 목록
    explanation = Column(Text, nullable=True)  # 해설
    ai_response = Column(Text, nullable=True)  # AI 응답 (프론트엔드 호환용)
    sub_questions = Column(JSONType, nullable=True)  # 하위 문항 리스트
    sources = Column(JSONType, nullable=True)  # 출처 리스트
    
    # 드래그 앤 드롭 문항에 필요한 필드
    drag_items = Column(JSONType, nullable=True)  # 드래그 가능한 아이템 목록
    drop_targets = Column(JSONType, nullable=True)  # 드롭 타깃 목록
    drag_drop_mapping = Column(JSONType, nullable=True)  # 아이템과 타깃 간 매핑 (정답)
    
    # OX 체크형 문항에 필요한 필드
    ox_statements = Column(JSONType, nullable=True)  # 각 행의 진술 내용
    ox_answers = Column(JSONType, nullable=True)  # 각 행별 정답 ('O' 또는 'X')
    
    # 문장 하이라이트 클릭형 문항에 필요한 필드
    text_block = Column(Text, nullable=True)  # 전체 텍스트 블록
    text_sentences = Column(JSONType, nullable=True)  # 문장 목록 (인덱스 또는 ID 포함)
    highlight_instruction = Column(Text, nullable=True)  # 하이라이트 관련 지시문
    correct_sentences = Column(JSONType, nullable=True)  # 정답 문장 인덱스 또는 ID 목록
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 관계 설정
    answers = relationship("Answer", back_populates="question")
    
    # JSON serialization/deserialization methods
    @property
    def options_list(self) -> Optional[PyList[Any]]:
        """Return options as a Python list"""
        if self.options is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.options, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.options)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing options JSON string: {e}, value: {self.options}")
                    return []
            elif isinstance(self.options, (list, tuple, set)):
                # It's already a list-like object
                return list(self.options)
            elif isinstance(self.options, dict):
                # It's a dict, wrap in a list
                return [self.options]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected options type: {type(self.options)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing options: {e}, value: {self.options}")
            return []
    
    @property
    def tags_list(self) -> PyList[str]:
        """Return tags as a Python list"""
        if self.tags is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.tags, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.tags)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing tags JSON string: {e}, value: {self.tags}")
                    return []
            elif isinstance(self.tags, (list, tuple, set)):
                # It's already a list-like object
                return list(self.tags)
            elif isinstance(self.tags, dict):
                # It's a dict, wrap in a list
                return [self.tags]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected tags type: {type(self.tags)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing tags: {e}, value: {self.tags}")
            return []
    
    @property
    def sub_questions_list(self) -> Optional[PyList[Dict[str, Any]]]:
        """Return sub_questions as a Python list"""
        if self.sub_questions is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.sub_questions, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.sub_questions)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing sub_questions JSON string: {e}, value: {self.sub_questions}")
                    return []
            elif isinstance(self.sub_questions, (list, tuple, set)):
                # It's already a list-like object
                return list(self.sub_questions)
            elif isinstance(self.sub_questions, dict):
                # It's a dict, wrap in a list
                return [self.sub_questions]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected sub_questions type: {type(self.sub_questions)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing sub_questions: {e}, value: {self.sub_questions}")
            return []
    
    @property
    def sources_list(self) -> Optional[PyList[Dict[str, Any]]]:
        """Return sources as a Python list"""
        if self.sources is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.sources, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.sources)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing sources JSON string: {e}, value: {self.sources}")
                    return []
            elif isinstance(self.sources, (list, tuple, set)):
                # It's already a list-like object
                return list(self.sources)
            elif isinstance(self.sources, dict):
                # It's a dict, wrap in a list
                return [self.sources]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected sources type: {type(self.sources)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing sources: {e}, value: {self.sources}")
            return []
            
    # 드래그 앤 드롭 관련 속성
    @property
    def drag_items_list(self) -> Optional[PyList[Dict[str, Any]]]:
        """Return drag_items as a Python list"""
        if self.drag_items is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.drag_items, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.drag_items)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing drag_items JSON string: {e}, value: {self.drag_items}")
                    return []
            elif isinstance(self.drag_items, (list, tuple, set)):
                # It's already a list-like object
                return list(self.drag_items)
            elif isinstance(self.drag_items, dict):
                # It's a dict, wrap in a list
                return [self.drag_items]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected drag_items type: {type(self.drag_items)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing drag_items: {e}, value: {self.drag_items}")
            return []
    
    @property
    def drop_targets_list(self) -> Optional[PyList[Dict[str, Any]]]:
        """Return drop_targets as a Python list"""
        if self.drop_targets is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.drop_targets, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.drop_targets)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing drop_targets JSON string: {e}, value: {self.drop_targets}")
                    return []
            elif isinstance(self.drop_targets, (list, tuple, set)):
                # It's already a list-like object
                return list(self.drop_targets)
            elif isinstance(self.drop_targets, dict):
                # It's a dict, wrap in a list
                return [self.drop_targets]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected drop_targets type: {type(self.drop_targets)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing drop_targets: {e}, value: {self.drop_targets}")
            return []
    
    @property
    def drag_drop_mapping_list(self) -> Optional[PyList[Dict[str, Any]]]:
        """Return drag_drop_mapping as a Python list"""
        if self.drag_drop_mapping is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.drag_drop_mapping, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.drag_drop_mapping)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing drag_drop_mapping JSON string: {e}, value: {self.drag_drop_mapping}")
                    return []
            elif isinstance(self.drag_drop_mapping, (list, tuple, set)):
                # It's already a list-like object
                return list(self.drag_drop_mapping)
            elif isinstance(self.drag_drop_mapping, dict):
                # It's a dict, wrap in a list
                return [self.drag_drop_mapping]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected drag_drop_mapping type: {type(self.drag_drop_mapping)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing drag_drop_mapping: {e}, value: {self.drag_drop_mapping}")
            return []
    
    # OX 체크 관련 속성
    @property
    def ox_statements_list(self) -> Optional[PyList[Dict[str, Any]]]:
        """Return ox_statements as a Python list"""
        if self.ox_statements is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.ox_statements, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.ox_statements)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing ox_statements JSON string: {e}, value: {self.ox_statements}")
                    return []
            elif isinstance(self.ox_statements, (list, tuple, set)):
                # It's already a list-like object
                return list(self.ox_statements)
            elif isinstance(self.ox_statements, dict):
                # It's a dict, wrap in a list
                return [self.ox_statements]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected ox_statements type: {type(self.ox_statements)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing ox_statements: {e}, value: {self.ox_statements}")
            return []
    
    @property
    def ox_answers_list(self) -> Optional[PyList[Dict[str, Any]]]:
        """Return ox_answers as a Python list"""
        if self.ox_answers is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.ox_answers, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.ox_answers)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing ox_answers JSON string: {e}, value: {self.ox_answers}")
                    return []
            elif isinstance(self.ox_answers, (list, tuple, set)):
                # It's already a list-like object
                return list(self.ox_answers)
            elif isinstance(self.ox_answers, dict):
                # It's a dict, wrap in a list
                return [self.ox_answers]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected ox_answers type: {type(self.ox_answers)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing ox_answers: {e}, value: {self.ox_answers}")
            return []
    
    # 문장 하이라이트 관련 속성
    @property
    def text_sentences_list(self) -> Optional[PyList[Dict[str, Any]]]:
        """Return text_sentences as a Python list"""
        if self.text_sentences is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.text_sentences, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.text_sentences)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing text_sentences JSON string: {e}, value: {self.text_sentences}")
                    return []
            elif isinstance(self.text_sentences, (list, tuple, set)):
                # It's already a list-like object
                return list(self.text_sentences)
            elif isinstance(self.text_sentences, dict):
                # It's a dict, wrap in a list
                return [self.text_sentences]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected text_sentences type: {type(self.text_sentences)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing text_sentences: {e}, value: {self.text_sentences}")
            return []
    
    @property
    def correct_sentences_list(self) -> Optional[PyList[Any]]:
        """Return correct_sentences as a Python list"""
        if self.correct_sentences is None:
            return []
            
        try:
            # Always ensure we're working with a string for json.loads
            if isinstance(self.correct_sentences, str):
                # It's a string, try to parse it
                try:
                    parsed_data = json.loads(self.correct_sentences)
                    if isinstance(parsed_data, list):
                        return parsed_data
                    elif isinstance(parsed_data, dict):
                        # Convert single dict to a list containing one dict
                        return [parsed_data]
                    else:
                        # Non-container values - wrap in a list
                        return [parsed_data]
                except Exception as e:
                    logger.error(f"Error parsing correct_sentences JSON string: {e}, value: {self.correct_sentences}")
                    return []
            elif isinstance(self.correct_sentences, (list, tuple, set)):
                # It's already a list-like object
                return list(self.correct_sentences)
            elif isinstance(self.correct_sentences, dict):
                # It's a dict, wrap in a list
                return [self.correct_sentences]
            else:
                # For other types, just return an empty list
                logger.warning(f"Unexpected correct_sentences type: {type(self.correct_sentences)}, returning empty list")
                return []
        except Exception as e:
            logger.error(f"Error processing correct_sentences: {e}, value: {self.correct_sentences}")
            return []

class Assessment(Base):
    __tablename__ = "assessments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    start_time = Column(DateTime(timezone=True), server_default=func.now())
    end_time = Column(DateTime(timezone=True), nullable=True)
    total_score = Column(Float, nullable=True)
    is_completed = Column(Boolean, default=False)
    
    # 관계 설정
    user = relationship("User", back_populates="assessments")
    answers = relationship("Answer", back_populates="assessment")

class Answer(Base):
    __tablename__ = "answers"
    
    id = Column(Integer, primary_key=True, index=True)
    assessment_id = Column(Integer, ForeignKey("assessments.id"))
    question_id = Column(Integer, ForeignKey("questions.id"))
    user_answer = Column(Text)
    is_correct = Column(Boolean, nullable=True)
    score = Column(Float, nullable=True)
    submitted_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 관계 설정
    assessment = relationship("Assessment", back_populates="answers")
    question = relationship("Question", back_populates="answers")
"""

    # Write the fixed content to the file
    try:
        with open(models_path, 'w', encoding='utf-8') as f:
            f.write(fixed_content)
        print(f"✓ Successfully updated models.py with fixed implementation")
        print("Restart the backend server for changes to take effect.")
    except Exception as e:
        print(f"Error writing to file: {e}")

if __name__ == "__main__":
    print("This script will completely replace models.py with a fixed version")
    print("A backup will be created at ./backend/app/models/models.py.fixed.backup")
    
    # Prompt for confirmation
    confirm = input("Do you want to continue? (yes/no): ")
    if confirm.lower() == 'yes':
        fix_models_directly()
    else:
        print("Operation cancelled.") 