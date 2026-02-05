<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-02-05 | Updated: 2026-02-05 -->

# Frontend - React TypeScript SPA

## Purpose

React 19 + TypeScript + Vite로 구성된 홈 파이낸스 단일 페이지 애플리케이션(SPA). FastAPI 백엔드와 통신하여 사용자의 재무 데이터를 시각화하고 관리하는 프론트엔드 인터페이스 제공.

## Key Files

| File | Description |
|------|-------------|
| `package.json` | npm 의존성 및 스크립트 (React 19, TypeScript 5.9) |
| `vite.config.ts` | Vite 빌드 도구 설정 (React 플러그인 포함) |
| `tsconfig.json` | TypeScript 프로젝트 참조 설정 |
| `tsconfig.app.json` | 애플리케이션 TypeScript 컴파일 설정 (strict mode) |
| `tsconfig.node.json` | Node.js 도구용 TypeScript 설정 |
| `eslint.config.js` | ESLint 린팅 규칙 (React Hooks, React Refresh) |
| `index.html` | HTML 진입점 (Vite SPA 템플릿) |

## Subdirectories

| Directory | Purpose |
|-----------|---------|
| `src/` | React 애플리케이션 소스 코드 |
| `src/assets/` | 정적 이미지, SVG, 폰트 등 |
| `public/` | 공개 정적 파일 (직접 제공됨) |
| `dist/` | 프로덕션 빌드 결과물 (생성됨) |
| `node_modules/` | npm 패키지 의존성 (생성됨) |

## For AI Agents

### Working In This Directory

When modifying frontend code:

1. **Always use TypeScript** - No JavaScript files in src/
2. **Follow ESLint rules** - Run `npm run lint` before committing
3. **Strict mode enabled** - TypeScript strict mode is required (`strict: true`)
4. **Functional components** - Use React Hooks, avoid class components
5. **Import React from 'react'** - Required for JSX transformation with React 19

### File Structure Conventions

```
src/
├── main.tsx          # Application entry point (renders root App)
├── App.tsx           # Root component
├── App.css           # Root component styles
├── index.css         # Global styles
└── assets/           # Static assets (images, SVGs, etc.)
    └── react.svg
```

### Component Development Guidelines

#### Functional Components with Hooks

```typescript
import { useState, useEffect } from 'react'

interface Props {
  title: string
  onSubmit: (value: string) => void
}

export function MyComponent({ title, onSubmit }: Props) {
  const [value, setValue] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    // Side effect logic
    return () => {
      // Cleanup
    }
  }, [])

  const handleClick = () => {
    onSubmit(value)
  }

  return (
    <div>
      <h1>{title}</h1>
      <button onClick={handleClick} disabled={loading}>
        Submit
      </button>
    </div>
  )
}
```

#### Styling Convention

- Use CSS Modules or inline styles for component-scoped styles
- Global styles in `index.css`
- Component-specific styles in `ComponentName.css` (co-located with component)

#### Type Safety

```typescript
// Always define interfaces for props
interface ButtonProps {
  label: string
  onClick: () => void
  disabled?: boolean
}

// Use proper typing for hooks
const [count, setCount] = useState<number>(0)
const [user, setUser] = useState<User | null>(null)
```

### Backend Integration

Frontend communicates with FastAPI backend at `http://localhost:8000` (development).

**API Communication Pattern:**

```typescript
// Fetch data from backend
const fetchData = async () => {
  try {
    const response = await fetch('http://localhost:8000/api/endpoint', {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
    })
    const data = await response.json()
    return data
  } catch (error) {
    console.error('API Error:', error)
  }
}
```

### React Hooks Best Practices

- Use `useState` for component state
- Use `useEffect` for side effects (API calls, subscriptions)
- Use `useCallback` for memoized callbacks passed to children
- Use `useMemo` for expensive computations
- Follow Hook Rules: Only call hooks at top level, in React function components

### Testing Requirements

Frontend includes testing infrastructure (to be implemented):

```bash
# Lint code before testing
npm run lint

# Type checking
npm run build  # Includes tsc -b check

# Format check
npm run lint:fix  # (if configured)
```

**Testing expectations:**
- Unit tests for utility functions
- Component tests for React components
- Integration tests for API communication
- E2E tests for critical user flows (PIN login, asset management)

### Development Commands

```bash
# Start development server (Vite HMR)
npm run dev              # Runs on http://localhost:5173

# Production build with type checking
npm run build            # Runs: tsc -b && vite build

# Preview production build locally
npm run preview          # Serves dist/ folder

# Lint and check code quality
npm run lint             # ESLint check

# Type check only
npx tsc --noEmit         # Check TypeScript without emitting
```

### Common Patterns

#### State Management
- Use local `useState` for component-scoped state
- Use Context API for shared application state (if needed)
- Consider state management library (Redux, Zustand) for complex state

#### Effects and Side Effects
```typescript
// Fetch on mount
useEffect(() => {
  fetchUser()
}, [])  // Empty dependency array

// Re-fetch when dependency changes
useEffect(() => {
  fetchTransactions(userId)
}, [userId])
```

#### Error Handling
```typescript
const [error, setError] = useState<string | null>(null)

const handleAction = async () => {
  try {
    await apiCall()
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Unknown error')
  }
}

if (error) {
  return <div className="error">{error}</div>
}
```

### Dependencies

#### Core

- **React 19.2.0** - UI framework with automatic JSX transformation
- **React DOM 19.2.0** - DOM rendering for React

#### Build & Development

- **Vite 7.2.4** - Fast build tool and dev server with HMR
- **@vitejs/plugin-react 5.1.1** - React plugin for Vite (SWC-based)

#### Type Safety

- **TypeScript ~5.9.3** - Static typing with strict mode
- **@types/react 19.2.5** - React type definitions
- **@types/react-dom 19.2.3** - React DOM type definitions
- **@types/node 24.10.1** - Node.js type definitions

#### Linting & Code Quality

- **ESLint 9.39.1** - JavaScript/TypeScript linter
- **@eslint/js 9.39.1** - ESLint JavaScript rules
- **typescript-eslint 8.46.4** - TypeScript ESLint rules
- **eslint-plugin-react-hooks 7.0.1** - React Hooks ESLint rules
- **eslint-plugin-react-refresh 0.4.24** - React Fast Refresh ESLint rules
- **globals 16.5.0** - Global variables for different environments

### ESLint Configuration

ESLint is configured with:
- ESLint recommended rules
- TypeScript ESLint rules
- React Hooks rules (dependency array checks)
- React Refresh rules (HMR compatibility)
- Browser environment globals

**Rule violations:** Fix all violations before committing. Use `npm run lint` to check.

### TypeScript Configuration

- **Target:** ES2022 (modern JavaScript features)
- **Module:** ESNext (modern module syntax)
- **JSX:** react-jsx (automatic JSX transformation)
- **Strict Mode:** Enabled (strict type checking)
- **Linting Checks:**
  - No unused locals
  - No unused parameters
  - No fallthrough cases in switch
  - No unchecked side effect imports

### Hot Module Replacement (HMR)

Vite enables fast HMR during development:
- Edit component → save → instant preview in browser
- State preserved where possible
- React Refresh compatible

### Build & Deployment

**Development Build:**
```bash
npm run dev
```
- Serves unminified code on localhost:5173
- HMR enabled for instant updates
- Source maps available

**Production Build:**
```bash
npm run build
```
- Type checks with TypeScript compiler (`tsc -b`)
- Minified and optimized output to `dist/`
- Ready for deployment to static hosting (Vercel, Netlify, S3, etc.)

**Preview Production Build:**
```bash
npm run preview
```
- Serves the `dist/` folder locally
- Useful for testing production build before deployment

### Environment Variables

Create `.env` file in root for development:

```
VITE_API_URL=http://localhost:8000
VITE_API_PREFIX=/api
```

Access in code:

```typescript
const apiUrl = import.meta.env.VITE_API_URL
```

### Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| Type error: "Type '...' is not assignable" | Check interface definitions, ensure prop types match |
| ESLint errors | Run `npm run lint`, fix violations manually or with auto-fix |
| HMR not working | Restart `npm run dev`, clear browser cache |
| Vite port already in use | Change port in `vite.config.ts` or kill existing process |
| Build fails | Check `npm run build` output, ensure TypeScript compiles |
| Unused import warnings | Remove imports, or add `@ts-expect-error` if intentional |

### Code Review Checklist

Before submitting code for review:

- [ ] All TypeScript types are correct (`npx tsc --noEmit` passes)
- [ ] ESLint rules pass (`npm run lint`)
- [ ] Build succeeds (`npm run build`)
- [ ] No unused variables or imports
- [ ] Components use functional syntax with Hooks
- [ ] Props are properly typed with interfaces
- [ ] Error handling implemented
- [ ] Accessibility considered (alt text, ARIA labels, semantic HTML)
- [ ] Performance optimized (no unnecessary re-renders, memoization where needed)

---

<!-- MANUAL: Any manually added notes below this line are preserved on regeneration -->
