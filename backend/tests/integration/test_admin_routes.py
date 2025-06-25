import pytest
from fastapi.testclient import TestClient

class TestAdminRoutes:
    """관리자 API 테스트"""
    
    def test_get_all_questions_unauthorized(self, client):
        """인증 없이 문항 조회 실패 테스트"""
        # When
        response = client.get("/api/admin/questions")
        
        # Then
        assert response.status_code == 401
    
    def test_get_all_questions_non_admin(self, client, auth_headers):
        """일반 사용자로 문항 조회 실패 테스트"""
        # When
        response = client.get("/api/admin/questions", headers=auth_headers)
        
        # Then
        assert response.status_code == 403
    
    def test_get_all_questions_success(self, client, admin_headers, sample_question):
        """관리자로 문항 조회 성공 테스트"""
        # When
        response = client.get("/api/admin/questions", headers=admin_headers)
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]["id"] == sample_question.id
        assert data[0]["title"] == sample_question.title
    
    def test_create_question_success(self, client, admin_headers):
        """문항 생성 성공 테스트"""
        # Given
        question_data = {
            "title": "새 테스트 문항",
            "stem": "이것은 새로운 테스트 문항입니다.",
            "question_type": "mcq",
            "options": ["A", "B", "C", "D"],
            "correct_answer": "B",
            "difficulty": 0.7,
            "tags": ["새문항", "테스트"],
            "explanation": "정답은 B입니다."
        }
        
        # When
        response = client.post("/api/admin/questions", 
                             json=question_data, 
                             headers=admin_headers)
        
        # Then
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == question_data["title"]
        assert data["stem"] == question_data["stem"]
        assert data["question_type"] == question_data["question_type"]
        assert data["options"] == question_data["options"]
        assert data["correct_answer"] == question_data["correct_answer"]
        assert data["id"] is not None
    
    def test_create_question_unauthorized(self, client):
        """인증 없이 문항 생성 실패 테스트"""
        # Given
        question_data = {
            "title": "테스트 문항",
            "stem": "테스트 지문",
            "question_type": "mcq"
        }
        
        # When
        response = client.post("/api/admin/questions", json=question_data)
        
        # Then
        assert response.status_code == 401
    
    def test_create_question_non_admin(self, client, auth_headers):
        """일반 사용자로 문항 생성 실패 테스트"""
        # Given
        question_data = {
            "title": "테스트 문항",
            "stem": "테스트 지문",
            "question_type": "mcq"
        }
        
        # When
        response = client.post("/api/admin/questions", 
                             json=question_data, 
                             headers=auth_headers)
        
        # Then
        assert response.status_code == 403
    
    def test_update_question_success(self, client, admin_headers, sample_question):
        """문항 수정 성공 테스트"""
        # Given
        update_data = {
            "title": "수정된 문항 제목",
            "stem": "수정된 문항 지문",
            "question_type": "mcq",
            "options": ["A", "B", "C", "D", "E"],
            "correct_answer": "C",
            "difficulty": 0.8,
            "tags": ["수정됨"],
            "explanation": "수정된 설명"
        }
        
        # When
        response = client.put(f"/api/admin/questions/{sample_question.id}",
                            json=update_data,
                            headers=admin_headers)
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["stem"] == update_data["stem"]
        assert data["options"] == update_data["options"]
        assert data["correct_answer"] == update_data["correct_answer"]
    
    def test_update_nonexistent_question(self, client, admin_headers):
        """존재하지 않는 문항 수정 실패 테스트"""
        # Given
        update_data = {
            "title": "존재하지 않는 문항",
            "stem": "테스트",
            "question_type": "mcq"
        }
        
        # When
        response = client.put("/api/admin/questions/99999",
                            json=update_data,
                            headers=admin_headers)
        
        # Then
        assert response.status_code == 404
    
    def test_delete_question_success(self, client, admin_headers, sample_question):
        """문항 삭제 성공 테스트"""
        # When
        response = client.delete(f"/api/admin/questions/{sample_question.id}",
                               headers=admin_headers)
        
        # Then
        assert response.status_code == 204
        
        # 삭제 확인
        get_response = client.get(f"/api/admin/questions/{sample_question.id}",
                                headers=admin_headers)
        assert get_response.status_code == 404
    
    def test_delete_nonexistent_question(self, client, admin_headers):
        """존재하지 않는 문항 삭제 실패 테스트"""
        # When
        response = client.delete("/api/admin/questions/99999",
                               headers=admin_headers)
        
        # Then
        assert response.status_code == 404
    
    def test_get_question_stats(self, client, admin_headers, sample_question):
        """문항 통계 조회 테스트"""
        # When
        response = client.get("/api/admin/stats/questions", headers=admin_headers)
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_user_stats(self, client, admin_headers, test_user):
        """사용자 통계 조회 테스트"""
        # When
        response = client.get("/api/admin/stats/users", headers=admin_headers)
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_all_users(self, client, admin_headers, test_user):
        """모든 사용자 조회 테스트"""
        # When
        response = client.get("/api/admin/users", headers=admin_headers)
        
        # Then
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        
        # 테스트 사용자가 포함되어 있는지 확인
        user_ids = [user["student_id"] for user in data]
        assert test_user.student_id in user_ids
    
    def test_create_complex_question_with_sub_questions(self, client, admin_headers):
        """하위 문항이 있는 복합 문항 생성 테스트"""
        # Given
        complex_question_data = {
            "title": "복합 문항 테스트",
            "stem": "다음 자료를 읽고 문항에 답하시오.",
            "question_type": "complex",
            "correct_answer": "",
            "difficulty": 0.6,
            "tags": ["복합", "테스트"],
            "explanation": "복합 문항 설명",
            "sub_questions": [
                {
                    "stem": "하위 문항 1",
                    "question_type": "mcq",
                    "options": ["A", "B", "C"],
                    "correct_answer": "A",
                    "difficulty": 0.4
                },
                {
                    "stem": "하위 문항 2",
                    "question_type": "essay",
                    "correct_answer": "키워드1, 키워드2",
                    "difficulty": 0.8
                }
            ],
            "sources": [
                {
                    "title": "테스트 자료",
                    "content": "자료 내용",
                    "source_type": "text"
                }
            ]
        }
        
        # When
        response = client.post("/api/admin/questions",
                             json=complex_question_data,
                             headers=admin_headers)
        
        # Then
        assert response.status_code == 201
        data = response.json()
        assert data["question_type"] == "complex"
        assert len(data["sub_questions"]) == 2
        assert len(data["sources"]) == 1
        assert data["sub_questions"][0]["stem"] == "하위 문항 1" 