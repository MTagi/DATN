import { ReactElement } from 'react';
import { render, RenderOptions } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

// Create a custom render function that includes providers
const AllTheProviders = ({ children }: { children: React.ReactNode }) => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
        gcTime: 0,
      },
    },
  });

  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        {children}
      </BrowserRouter>
    </QueryClientProvider>
  );
};

const customRender = (
  ui: ReactElement,
  options?: Omit<RenderOptions, 'wrapper'>,
) => render(ui, { wrapper: AllTheProviders, ...options });

export * from '@testing-library/react';
export { customRender as render };

// Mock data factories
export const mockUser = (overrides = {}) => ({
  id: 'user-1',
  email: 'test@example.com',
  name: 'Test User',
  role: 'TEACHER',
  ...overrides,
});

export const mockQuestion = (overrides = {}) => ({
  id: 'question-1',
  content: 'What is 2+2?',
  subject: 'Math',
  topic: 'Arithmetic',
  grade_level: 1,
  difficulty: 'easy',
  type: 'MCQ',
  answers: [
    { id: '1', content: '3', is_correct: false },
    { id: '2', content: '4', is_correct: true },
    { id: '3', content: '5', is_correct: false },
  ],
  created_at: new Date().toISOString(),
  updated_at: new Date().toISOString(),
  ...overrides,
});

export const mockExam = (overrides = {}) => ({
  id: 'exam-1',
  title: 'Math Midterm',
  description: 'Midterm examination',
  subject: 'Math',
  grade_level: 10,
  duration_minutes: 60,
  total_marks: 100,
  passing_marks: 50,
  created_at: new Date().toISOString(),
  ...overrides,
});

export const mockExamSchedule = (overrides = {}) => ({
  id: 'schedule-1',
  paper_id: 'exam-1',
  starts_at: new Date(Date.now() + 86400000).toISOString(), // Tomorrow
  ends_at: new Date(Date.now() + 90000000).toISOString(),
  status: 'SCHEDULED',
  ...overrides,
});

export const mockSubmission = (overrides = {}) => ({
  id: 'submission-1',
  schedule_id: 'schedule-1',
  student_id: 'student-1',
  status: 'IN_PROGRESS',
  started_at: new Date().toISOString(),
  answers: [],
  ...overrides,
});

// API mock helpers
export const mockApiResponse = <T,>(data: T, status = 200) => ({
  ok: status >= 200 && status < 300,
  status,
  json: async () => data,
});

export const mockApiError = (message: string, status = 400) => ({
  ok: false,
  status,
  json: async () => ({ detail: message }),
});

// Wait utilities
export const waitFor = (callback: () => void, timeout = 1000) => {
  return new Promise((resolve, reject) => {
    const startTime = Date.now();
    const interval = setInterval(() => {
      try {
        callback();
        clearInterval(interval);
        resolve(true);
      } catch (error) {
        if (Date.now() - startTime > timeout) {
          clearInterval(interval);
          reject(error);
        }
      }
    }, 50);
  });
};
