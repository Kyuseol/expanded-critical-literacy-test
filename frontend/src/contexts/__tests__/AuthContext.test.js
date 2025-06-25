import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { AuthProvider, useAuth } from '../AuthContext';

// Mock API
jest.mock('../../services/api', () => ({
  testLogin: jest.fn(),
}));

// Test component to use AuthContext
const TestComponent = () => {
  const { user, login, logout, loading } = useAuth();
  
  return (
    <div>
      <div data-testid="loading">{loading ? 'Loading' : 'Not Loading'}</div>
      <div data-testid="user">{user ? user.name : 'No User'}</div>
      <button onClick={() => login('20230001', '홍길동')}>Login</button>
      <button onClick={logout}>Logout</button>
    </div>
  );
};

const MockedAuthProvider = ({ children }) => (
  <AuthProvider>
    {children}
  </AuthProvider>
);

describe('AuthContext', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    localStorage.clear();
  });

  test('초기 상태가 올바르게 설정된다', () => {
    render(
      <MockedAuthProvider>
        <TestComponent />
      </MockedAuthProvider>
    );

    expect(screen.getByTestId('loading')).toHaveTextContent('Not Loading');
    expect(screen.getByTestId('user')).toHaveTextContent('No User');
  });

  test('로그인 성공 시 사용자 정보가 설정된다', async () => {
    const mockApi = require('../../services/api');
    mockApi.testLogin.mockResolvedValue({
      data: { 
        access_token: 'mock-token', 
        user: { name: '홍길동', student_id: '20230001' } 
      }
    });

    render(
      <MockedAuthProvider>
        <TestComponent />
      </MockedAuthProvider>
    );

    const loginButton = screen.getByText('Login');
    fireEvent.click(loginButton);

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('홍길동');
    });

    expect(mockApi.testLogin).toHaveBeenCalledWith('20230001', '홍길동');
  });

  test('로그인 실패 시 에러가 처리된다', async () => {
    const mockApi = require('../../services/api');
    mockApi.testLogin.mockRejectedValue(new Error('Login failed'));

    render(
      <MockedAuthProvider>
        <TestComponent />
      </MockedAuthProvider>
    );

    const loginButton = screen.getByText('Login');
    fireEvent.click(loginButton);

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('No User');
    });
  });

  test('로그아웃 시 사용자 정보가 초기화된다', async () => {
    const mockApi = require('../../services/api');
    mockApi.testLogin.mockResolvedValue({
      data: { 
        access_token: 'mock-token', 
        user: { name: '홍길동', student_id: '20230001' } 
      }
    });

    render(
      <MockedAuthProvider>
        <TestComponent />
      </MockedAuthProvider>
    );

    // 먼저 로그인
    const loginButton = screen.getByText('Login');
    fireEvent.click(loginButton);

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('홍길동');
    });

    // 로그아웃
    const logoutButton = screen.getByText('Logout');
    fireEvent.click(logoutButton);

    await waitFor(() => {
      expect(screen.getByTestId('user')).toHaveTextContent('No User');
    });
  });
}); 