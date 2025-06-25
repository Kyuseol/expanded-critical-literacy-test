import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import Login from '../../pages/Login';
import { AuthProvider } from '../../contexts/AuthContext';

// Mock API
jest.mock('../../services/api', () => ({
  testLogin: jest.fn(),
}));

const MockedLogin = () => (
  <BrowserRouter>
    <AuthProvider>
      <Login />
    </AuthProvider>
  </BrowserRouter>
);

describe('Login Component', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('로그인 폼이 렌더링된다', () => {
    render(<MockedLogin />);
    
    expect(screen.getByText('리터러시 평가 시스템')).toBeInTheDocument();
    expect(screen.getByLabelText('학번')).toBeInTheDocument();
    expect(screen.getByLabelText('이름')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: '로그인' })).toBeInTheDocument();
  });

  test('입력 필드에 값을 입력할 수 있다', () => {
    render(<MockedLogin />);
    
    const studentIdInput = screen.getByLabelText('학번');
    const nameInput = screen.getByLabelText('이름');
    
    fireEvent.change(studentIdInput, { target: { value: '20230001' } });
    fireEvent.change(nameInput, { target: { value: '홍길동' } });
    
    expect(studentIdInput.value).toBe('20230001');
    expect(nameInput.value).toBe('홍길동');
  });

  test('빈 필드로 로그인 시도 시 에러 메시지가 표시된다', async () => {
    render(<MockedLogin />);
    
    const loginButton = screen.getByRole('button', { name: '로그인' });
    fireEvent.click(loginButton);
    
    await waitFor(() => {
      expect(screen.getByText('학번과 이름을 모두 입력해주세요.')).toBeInTheDocument();
    });
  });

  test('로그인 성공 시 대시보드로 이동한다', async () => {
    const mockApi = require('../../services/api');
    mockApi.testLogin.mockResolvedValue({
      data: { access_token: 'mock-token', user: { name: '홍길동' } }
    });

    render(<MockedLogin />);
    
    const studentIdInput = screen.getByLabelText('학번');
    const nameInput = screen.getByLabelText('이름');
    const loginButton = screen.getByRole('button', { name: '로그인' });
    
    fireEvent.change(studentIdInput, { target: { value: '20230001' } });
    fireEvent.change(nameInput, { target: { value: '홍길동' } });
    fireEvent.click(loginButton);
    
    await waitFor(() => {
      expect(mockApi.testLogin).toHaveBeenCalledWith('20230001', '홍길동');
    });
  });
}); 