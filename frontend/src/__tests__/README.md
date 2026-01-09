# Frontend Test Suite

Comprehensive test suite for the Test Bank System frontend application.

## Test Structure

```
src/__tests__/
├── setup.ts                    # Test environment setup
├── README.md                   # This file
├── utils/
│   └── test-utils.tsx         # Custom render and mock factories
├── components/                 # Component unit tests
│   ├── Auth.test.tsx
│   ├── QuestionForm.test.tsx
│   ├── ExamBuilder.test.tsx
│   └── ...
├── hooks/                      # Custom hooks tests
│   ├── useAuth.test.ts
│   ├── useQuestions.test.ts
│   └── ...
└── integration/                # Integration tests
    ├── exam-flow.test.tsx
    ├── question-lifecycle.test.tsx
    └── ...
```

## Technologies

- **Vitest**: Fast unit test framework
- **React Testing Library**: Component testing utilities
- **MSW**: API mocking
- **@testing-library/user-event**: User interaction simulation

## Running Tests

### Run all tests
```bash
npm test
```

### Run tests in watch mode
```bash
npm run test:watch
```

### Run with coverage
```bash
npm run test:coverage
```

### Run specific test file
```bash
npm test Auth.test.tsx
```

### Run tests matching pattern
```bash
npm test -- --grep="login"
```

### Run in UI mode
```bash
npm run test:ui
```

## Test Patterns

### Component Testing

```typescript
import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent } from '../utils/test-utils';
import MyComponent from '../../components/MyComponent';

describe('MyComponent', () => {
  it('renders correctly', () => {
    render(<MyComponent />);
    expect(screen.getByText('Hello')).toBeInTheDocument();
  });

  it('handles user interaction', async () => {
    render(<MyComponent />);
    const button = screen.getByRole('button');

    fireEvent.click(button);

    await waitFor(() => {
      expect(screen.getByText('Clicked')).toBeInTheDocument();
    });
  });
});
```

### Hook Testing

```typescript
import { renderHook, waitFor } from '@testing-library/react';
import { useMyHook } from '../../hooks/useMyHook';

describe('useMyHook', () => {
  it('returns expected value', () => {
    const { result } = renderHook(() => useMyHook());
    expect(result.current.value).toBe('expected');
  });
});
```

### Integration Testing

```typescript
describe('User Flow', () => {
  it('completes full flow', async () => {
    // 1. Render initial page
    // 2. Perform user actions
    // 3. Assert expected outcomes
    // 4. Verify API calls
  });
});
```

## Mock Data

Use mock factories from `test-utils.tsx`:

```typescript
import { mockUser, mockQuestion, mockExam } from '../utils/test-utils';

const user = mockUser({ role: 'TEACHER' });
const question = mockQuestion({ difficulty: 'hard' });
const exam = mockExam({ duration_minutes: 120 });
```

## API Mocking

Use MSW for API mocking:

```typescript
import { rest } from 'msw';
import { setupServer } from 'msw/node';

const server = setupServer(
  rest.get('/api/questions', (req, res, ctx) => {
    return res(ctx.json([mockQuestion()]));
  })
);

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());
```

## Test Coverage Goals

| Category | Target |
|----------|--------|
| Components | 80% |
| Hooks | 90% |
| Utils | 85% |
| Integration | 70% |
| Overall | 80% |

## Best Practices

### 1. Test User Behavior, Not Implementation
```typescript
// ❌ Bad - testing implementation
expect(component.state.count).toBe(1);

// ✅ Good - testing user-visible behavior
expect(screen.getByText('Count: 1')).toBeInTheDocument();
```

### 2. Use Semantic Queries
```typescript
// ❌ Avoid - fragile to changes
screen.getByTestId('submit-button');

// ✅ Prefer - accessible and semantic
screen.getByRole('button', { name: /submit/i });
```

### 3. Wait for Async Updates
```typescript
// ❌ Bad - race conditions
expect(screen.getByText('Loaded')).toBeInTheDocument();

// ✅ Good - wait for async state
await waitFor(() => {
  expect(screen.getByText('Loaded')).toBeInTheDocument();
});
```

### 4. Clean Up After Tests
```typescript
afterEach(() => {
  vi.clearAllMocks();
  localStorage.clear();
  cleanup();
});
```

### 5. Test Accessibility
```typescript
it('is accessible', async () => {
  const { container } = render(<MyComponent />);
  const results = await axe(container);
  expect(results).toHaveNoViolations();
});
```

## Common Issues

### Tests Timeout
```typescript
// Increase timeout for slow tests
it('slow test', async () => {
  // ...
}, 10000); // 10 second timeout
```

### Cannot Find Element
```typescript
// Use findBy for async elements
const element = await screen.findByText('Loaded');

// Use getAllBy for multiple elements
const items = screen.getAllByRole('listitem');
```

### Router Issues
```typescript
// Use test-utils render which includes BrowserRouter
import { render } from '../utils/test-utils';
```

### Query Errors
```typescript
// Use queryBy when element might not exist
const element = screen.queryByText('Maybe');
expect(element).not.toBeInTheDocument();
```

## Debugging Tests

### View Component Output
```typescript
import { debug } from '@testing-library/react';

it('test', () => {
  const { debug } = render(<MyComponent />);
  debug(); // Prints component HTML
});
```

### Interactive Debugging
```typescript
import { screen } from '@testing-library/react';

it('test', () => {
  render(<MyComponent />);
  screen.logTestingPlaygroundURL(); // Opens interactive debugger
});
```

### Verbose Output
```bash
npm test -- --reporter=verbose
```

## CI/CD Integration

Tests run automatically on:
- Pull requests
- Main branch pushes
- Pre-deployment

Required checks:
- ✅ All tests pass
- ✅ Coverage >= 80%
- ✅ No console errors
- ✅ Build succeeds

## Writing New Tests

### Checklist
- [ ] Test renders without errors
- [ ] Test user interactions
- [ ] Test error states
- [ ] Test loading states
- [ ] Test accessibility
- [ ] Test responsive behavior
- [ ] Mock API calls
- [ ] Clean up after test

### Example Template
```typescript
import { describe, it, expect, beforeEach } from 'vitest';
import { render, screen } from '../utils/test-utils';

describe('ComponentName', () => {
  beforeEach(() => {
    // Setup
  });

  describe('Feature', () => {
    it('does something', () => {
      // Arrange
      render(<Component />);

      // Act
      // user actions

      // Assert
      expect(result).toBe(expected);
    });
  });
});
```

## Resources

- [Vitest Docs](https://vitest.dev/)
- [React Testing Library](https://testing-library.com/react)
- [Testing Playground](https://testing-playground.com/)
- [Common Mistakes](https://kentcdodds.com/blog/common-mistakes-with-react-testing-library)

## Contact

For test-related questions, contact the frontend team.
