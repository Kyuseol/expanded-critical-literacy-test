import React from 'react';
import { render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import Assessment from '../pages/Assessment';
import { AuthProvider } from '../contexts/AuthContext';
import { AssessmentProvider } from '../contexts/AssessmentContext';
import { OfflineAnswerProvider } from '../contexts/OfflineAnswerContext';

// Mock the necessary providers and contexts
jest.mock('../contexts/AuthContext', () => ({
  useAuth: () => ({
    user: { id: 'test-user-id' },
    isAuthenticated: true
  }),
  AuthProvider: ({ children }) => <div data-testid="auth-provider">{children}</div>
}));

jest.mock('../contexts/AssessmentContext', () => {
  const mockFetchQuestions = jest.fn().mockResolvedValue([
    { id: 1, question_type: 'mcq', title: 'Test Question', sub_questions: [] }
  ]);
  const mockStartAssessment = jest.fn().mockResolvedValue({ id: 'test-assessment' });
  
  return {
    useAssessment: () => ({
      assessment: { id: 'test-assessment' },
      questions: [{ id: 1, question_type: 'mcq', title: 'Test Question', sub_questions: [] }],
      currentQuestion: { id: 1, question_type: 'mcq', title: 'Test Question', sub_questions: [] },
      currentQuestionIndex: 0,
      answers: {},
      loading: false,
      error: null,
      setAnswers: jest.fn(),
      nextQuestion: jest.fn(),
      prevQuestion: jest.fn(),
      submitAssessment: jest.fn(),
      fetchQuestions: mockFetchQuestions,
      startAssessment: mockStartAssessment,
      saveAnswer: jest.fn(),
      isOnline: true,
      hasPendingAnswers: false,
      syncPendingAnswers: jest.fn()
    }),
    AssessmentProvider: ({ children }) => <div data-testid="assessment-provider">{children}</div>
  };
});

jest.mock('../contexts/OfflineAnswerContext', () => ({
  useOfflineAnswers: () => ({
    addPendingAnswer: jest.fn(),
    isOnline: true,
    hasPendingAnswers: false,
    syncPendingAnswers: jest.fn()
  }),
  OfflineAnswerProvider: ({ children }) => <div data-testid="offline-provider">{children}</div>
}));

// Mock the components used in Assessment
jest.mock('../components/DragDrop', () => () => <div data-testid="drag-drop">Drag Drop Component</div>);
jest.mock('../components/OXCheck', () => () => <div data-testid="ox-check">OX Check Component</div>);
jest.mock('../components/SentenceHighlight', () => () => <div data-testid="sentence-highlight">Sentence Highlight Component</div>);

// Helper function to wrap component with necessary providers
const renderWithProviders = (ui) => {
  return render(
    <MemoryRouter>
      <AuthProvider>
        <OfflineAnswerProvider>
          <AssessmentProvider>
            {ui}
          </AssessmentProvider>
        </OfflineAnswerProvider>
      </AuthProvider>
    </MemoryRouter>
  );
};

describe('Assessment Component', () => {
  // Basic rendering test
  test('renders without crashing', () => {
    renderWithProviders(<Assessment />);
    // If it renders without error, the test passes
  });
  
  // Test processSubQuestionData function exists
  test('processSubQuestionData function is defined', () => {
    // This test verifies that the function causing the runtime error exists
    // Access the function from the module
    const AssessmentModule = require('../pages/Assessment');
    
    // Check if processSubQuestionData is exported
    expect(typeof AssessmentModule.processSubQuestionData).toBe('function');
    
    // Test the function with a sample input
    const testSubQuestion = {
      question_type: 'sentence_highlight',
      text_block: 'This is a test. This is another test.'
    };
    
    const processed = AssessmentModule.processSubQuestionData(testSubQuestion);
    expect(processed.text_sentences).toEqual(['This is a test.', 'This is another test.']);
  });
  
  // Test for loading state
  test('shows loading indicator when loading', () => {
    // Override the mock to set loading to true
    jest.spyOn(require('../contexts/AssessmentContext'), 'useAssessment').mockImplementation(() => ({
      assessment: null,
      questions: [],
      currentQuestion: null,
      currentQuestionIndex: 0,
      answers: {},
      loading: true,
      error: null,
      setAnswers: jest.fn(),
      nextQuestion: jest.fn(),
      prevQuestion: jest.fn(),
      submitAssessment: jest.fn(),
      fetchQuestions: jest.fn(),
      startAssessment: jest.fn(),
      saveAnswer: jest.fn(),
      isOnline: true,
      hasPendingAnswers: false,
      syncPendingAnswers: jest.fn()
    }));
    
    renderWithProviders(<Assessment />);
    expect(screen.getByRole('progressbar')).toBeInTheDocument();
  });
  
  // Test for error state
  test('shows error message when there is an error', () => {
    const errorMessage = 'Test error message';
    
    // Override the mock to set error
    jest.spyOn(require('../contexts/AssessmentContext'), 'useAssessment').mockImplementation(() => ({
      assessment: null,
      questions: [],
      currentQuestion: null,
      currentQuestionIndex: 0,
      answers: {},
      loading: false,
      error: errorMessage,
      setAnswers: jest.fn(),
      nextQuestion: jest.fn(),
      prevQuestion: jest.fn(),
      submitAssessment: jest.fn(),
      fetchQuestions: jest.fn(),
      startAssessment: jest.fn(),
      saveAnswer: jest.fn(),
      isOnline: true,
      hasPendingAnswers: false,
      syncPendingAnswers: jest.fn()
    }));
    
    renderWithProviders(<Assessment />);
    expect(screen.getByText(errorMessage)).toBeInTheDocument();
  });
}); 