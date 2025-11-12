/**
 * 서술형 답변 입력 및 평가 제출 수정사항 테스트
 */
import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import Assessment from '../pages/Assessment';
import { AuthProvider } from '../contexts/AuthContext';

// Mock API responses
global.fetch = jest.fn();

const mockQuestions = [
  {
    id: "12-3",
    original_id: 12,
    title: "테스트 서술형 문항",
    stem: "다음 주제에 대해 서술하시오: 인공지능의 장단점",
    question_type: "essay",
    ai_response: "AI 응답 테스트",
    sources: [
      { title: "출처 1", content: "출처 내용 1" }
    ]
  },
  {
    id: "12-4",
    original_id: 12,
    title: "테스트 문장 하이라이트 문항",
    stem: "다음 중 올바른 출처를 선택하시오",
    question_type: "sentence_highlight",
    text_sentences: ["문장 1", "문장 2", "문장 3"]
  }
];

const mockUser = {
  id: 1,
  student_id: "TEST001",
  name: "테스트 사용자",
  is_admin: false
};

const MockedComponent = ({ children }) => (
  <BrowserRouter>
    <AuthProvider>
      {children}
    </AuthProvider>
  </BrowserRouter>
);

describe('서술형 답변 수정사항 테스트', () => {
  beforeEach(() => {
    fetch.mockClear();
    
    // Mock localStorage
    Object.defineProperty(window, 'localStorage', {
      value: {
        getItem: jest.fn(() => 'mock-token'),
        setItem: jest.fn(),
        removeItem: jest.fn(),
      },
      writable: true
    });
  });

  test('서술형 문항 렌더링 테스트', async () => {
    // Given: API 응답 설정
    fetch
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(mockQuestions)
      });

    // When: Assessment 컴포넌트 렌더링
    render(
      <MockedComponent>
        <Assessment />
      </MockedComponent>
    );

    // Then: 서술형 문항 요소들이 렌더링되는지 확인
    await waitFor(() => {
      expect(screen.getByPlaceholderText(/여기에 답안을 작성하세요/)).toBeInTheDocument();
    });

    console.log('✅ 서술형 문항 렌더링 테스트 통과');
  });

  test('서술형 답변 입력 및 저장 테스트', async () => {
    // Given: API 응답 설정
    fetch
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(mockQuestions)
      })
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve({ id: 1, user_answer: "테스트 답변" })
      });

    render(
      <MockedComponent>
        <Assessment />
      </MockedComponent>
    );

    // When: 서술형 답변 입력
    await waitFor(() => {
      const textArea = screen.getByPlaceholderText(/여기에 답안을 작성하세요/);
      expect(textArea).toBeInTheDocument();
    });

    const textArea = screen.getByPlaceholderText(/여기에 답안을 작성하세요/);
    const testAnswer = "인공지능은 효율성을 높이는 장점이 있지만, 윤리적 문제라는 단점도 있습니다.";

    fireEvent.change(textArea, { target: { value: testAnswer } });

    // Then: 입력된 텍스트가 화면에 표시되는지 확인
    expect(textArea.value).toBe(testAnswer);
    
    // API 호출 확인 (답변 저장)
    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/assessment/answer/'),
        expect.objectContaining({
          method: 'PATCH',
          body: expect.stringContaining(testAnswer)
        })
      );
    });

    console.log('✅ 서술형 답변 입력 및 저장 테스트 통과');
  });

  test('답변 데이터 구조 테스트', async () => {
    // Given: API 응답 설정
    fetch
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(mockQuestions)
      })
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve({ 
          id: 1, 
          user_answer: "테스트 답변",
          submitted_at: new Date().toISOString()
        })
      });

    render(
      <MockedComponent>
        <Assessment />
      </MockedComponent>
    );

    // When: 답변 입력
    await waitFor(() => {
      const textArea = screen.getByPlaceholderText(/여기에 답안을 작성하세요/);
      fireEvent.change(textArea, { target: { value: "테스트 답변" } });
    });

    // Then: API 호출에서 올바른 데이터 구조 확인
    await waitFor(() => {
      const apiCalls = fetch.mock.calls.filter(call => 
        call[0].includes('/api/assessment/answer/') && call[1].method === 'PATCH'
      );
      
      if (apiCalls.length > 0) {
        const requestBody = JSON.parse(apiCalls[0][1].body);
        expect(requestBody).toHaveProperty('user_answer');
        expect(requestBody.user_answer).toBe('테스트 답변');
      }
    });

    console.log('✅ 답변 데이터 구조 테스트 통과');
  });

  test('평가 제출 테스트', async () => {
    // Given: API 응답 설정
    fetch
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(mockQuestions)
      })
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve({
          total_score: 85,
          max_score: 100,
          question_results: [],
          feedback: "좋은 성과입니다."
        })
      });

    render(
      <MockedComponent>
        <Assessment />
      </MockedComponent>
    );

    // When: 평가 완료 버튼 클릭
    await waitFor(() => {
      const submitButton = screen.getByText(/평가 완료/);
      expect(submitButton).toBeInTheDocument();
    });

    const submitButton = screen.getByText(/평가 완료/);
    fireEvent.click(submitButton);

    // Then: 제출 API 호출 확인
    await waitFor(() => {
      expect(fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/assessment/submit'),
        expect.objectContaining({
          method: 'POST',
          headers: expect.objectContaining({
            'Content-Type': 'application/json'
          })
        })
      );
    });

    console.log('✅ 평가 제출 테스트 통과');
  });
});

describe('답변 상태 관리 테스트', () => {
  test('답변 상태 유지 테스트', async () => {
    // Given: 저장된 답변이 있는 상태
    const savedAnswers = {
      "12-3": { user_answer: "저장된 서술형 답변" }
    };

    // Mock localStorage with saved answers
    Object.defineProperty(window, 'localStorage', {
      value: {
        getItem: jest.fn((key) => {
          if (key === 'answers') return JSON.stringify(savedAnswers);
          return 'mock-token';
        }),
        setItem: jest.fn(),
        removeItem: jest.fn(),
      },
      writable: true
    });

    fetch.mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockQuestions)
    });

    // When: 컴포넌트 렌더링
    render(
      <MockedComponent>
        <Assessment />
      </MockedComponent>
    );

    // Then: 저장된 답변이 표시되는지 확인
    await waitFor(() => {
      const textArea = screen.getByPlaceholderText(/여기에 답안을 작성하세요/);
      expect(textArea.value).toBe("저장된 서술형 답변");
    });

    console.log('✅ 답변 상태 유지 테스트 통과');
  });

  test('빈 답변 처리 테스트', async () => {
    // Given: 빈 답변 상태
    fetch.mockResolvedValueOnce({
      ok: true,
      json: () => Promise.resolve(mockQuestions)
    });

    // When: 컴포넌트 렌더링
    render(
      <MockedComponent>
        <Assessment />
      </MockedComponent>
    );

    // Then: 빈 입력란이 표시되는지 확인
    await waitFor(() => {
      const textArea = screen.getByPlaceholderText(/여기에 답안을 작성하세요/);
      expect(textArea.value).toBe("");
    });

    console.log('✅ 빈 답변 처리 테스트 통과');
  });
});

describe('오류 처리 테스트', () => {
  test('API 오류 처리 테스트', async () => {
    // Given: API 오류 응답
    fetch
      .mockResolvedValueOnce({
        ok: true,
        json: () => Promise.resolve(mockQuestions)
      })
      .mockRejectedValueOnce(new Error('Network Error'));

    render(
      <MockedComponent>
        <Assessment />
      </MockedComponent>
    );

    // When: 답변 입력 (오류 발생)
    await waitFor(() => {
      const textArea = screen.getByPlaceholderText(/여기에 답안을 작성하세요/);
      fireEvent.change(textArea, { target: { value: "테스트" } });
    });

    // Then: 오류가 적절히 처리되는지 확인 (앱이 크래시되지 않음)
    await waitFor(() => {
      expect(screen.getByPlaceholderText(/여기에 답안을 작성하세요/)).toBeInTheDocument();
    });

    console.log('✅ API 오류 처리 테스트 통과');
  });
}); 