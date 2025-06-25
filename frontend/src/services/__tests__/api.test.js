import axios from 'axios';
import api from '../api';

// Mock axios
jest.mock('axios');
const mockedAxios = axios;

describe('API Service', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    // localStorage mock
    Object.defineProperty(window, 'localStorage', {
      value: {
        getItem: jest.fn(),
        setItem: jest.fn(),
        removeItem: jest.fn(),
        clear: jest.fn(),
      },
      writable: true,
    });
  });

  describe('testLogin', () => {
    test('성공적인 로그인 요청', async () => {
      const mockResponse = {
        ok: true,
        json: jest.fn().mockResolvedValue({
          access_token: 'mock-token',
          user: { name: '홍길동', student_id: '20230001' }
        })
      };

      global.fetch = jest.fn().mockResolvedValue(mockResponse);

      const result = await api.testLogin('20230001', '홍길동');

      expect(fetch).toHaveBeenCalledWith('http://localhost:8000/api/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
          'Accept': 'application/json',
        },
        credentials: 'include',
        mode: 'cors',
        body: 'username=20230001&password=홍길동',
      });

      expect(result.data.access_token).toBe('mock-token');
      expect(localStorage.setItem).toHaveBeenCalledWith('token', 'mock-token');
    });

    test('로그인 실패 시 에러 처리', async () => {
      const mockResponse = {
        ok: false,
        status: 401,
        json: jest.fn().mockResolvedValue({
          detail: '인증 실패'
        })
      };

      global.fetch = jest.fn().mockResolvedValue(mockResponse);

      await expect(api.testLogin('wrong', 'credentials')).rejects.toThrow();
    });
  });

  describe('getQuestions', () => {
    test('문항 목록 조회 성공', async () => {
      const mockQuestions = [
        { id: 1, title: '테스트 문항 1' },
        { id: 2, title: '테스트 문항 2' }
      ];

      mockedAxios.get.mockResolvedValue({ data: mockQuestions });

      const result = await api.getQuestions();

      expect(mockedAxios.get).toHaveBeenCalledWith('/api/assessment/questions');
      expect(result).toEqual(mockQuestions);
    });

    test('문항 목록 조회 실패', async () => {
      mockedAxios.get.mockRejectedValue(new Error('Network Error'));

      await expect(api.getQuestions()).rejects.toThrow('Network Error');
    });
  });

  describe('submitAnswer', () => {
    test('답안 제출 성공', async () => {
      const mockResponse = { success: true, score: 85 };
      mockedAxios.post.mockResolvedValue({ data: mockResponse });

      const answerData = {
        question_id: 1,
        answer: 'A',
        time_spent: 30
      };

      const result = await api.submitAnswer(answerData);

      expect(mockedAxios.post).toHaveBeenCalledWith('/api/assessment/submit', answerData);
      expect(result).toEqual(mockResponse);
    });
  });
}); 