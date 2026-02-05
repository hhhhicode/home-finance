<!-- Parent: ../AGENTS.md -->

# React Application Source Code (`src/`)

**Purpose:** Main React source code directory containing the application entry point, root component, global styles, and static assets.

**Tech Stack:** React 18, TypeScript, Vite, CSS

---

## Key Files

| File | Purpose | Type |
|------|---------|------|
| `main.tsx` | Application entry point | TypeScript React |
| `App.tsx` | Root React component | TypeScript React |
| `App.css` | App component specific styles | CSS |
| `index.css` | Global application styles | CSS |
| `vite-env.d.ts` | Vite type declarations | TypeScript Declaration |

### File Descriptions

#### `main.tsx`
- **Role:** Application bootstrap file
- **Entry Point:** Renders the React app to the DOM at `#root` element
- **Key Imports:** React StrictMode, ReactDOM createRoot, index.css, App component
- **Pattern:** StrictMode wrapper for development warnings
- **Exports:** None (bootstraps application)

#### `App.tsx`
- **Role:** Root React component
- **Pattern:** Functional component using React hooks
- **State:** Manages `count` state with `useState` hook
- **Features:** Demo counter, asset imports, CSS class binding
- **Exports:** Default export (App component)
- **Styling:** Uses CSS class names (`logo`, `card`, `read-the-docs`)

#### `App.css`
- **Role:** Styles for App component and root container
- **Selectors:**
  - `#root` - Max-width container with padding and centered text
  - `.logo` - Image styling with hover effects
  - `.logo.react` - React logo specific hover animation
  - `.card` - Card container styling
  - `.read-the-docs` - Documentation link styling
- **Animations:** Logo spin animation (reduced motion aware)
- **Responsive:** Media query for reduced motion preference

#### `index.css`
- **Role:** Global application styles
- **Scope:** Root CSS variables, base element styles
- **Coverage:**
  - Color scheme (light/dark mode support)
  - Typography (font family, line-height, font-weight)
  - Anchor tags styling
  - Button styling and states
  - Responsive design for light mode

#### `vite-env.d.ts`
- **Role:** Type definitions for Vite client
- **Content:** `/// <reference types="vite/client" />` directive
- **Purpose:** Enables Vite-specific module resolution and asset imports

---

## Subdirectories

| Directory | Purpose | Contents |
|-----------|---------|----------|
| `assets/` | Static assets directory | SVG images, icons |

### `assets/` Details

**Path:** `src/assets/`

**Contents:**
- `react.svg` - React logo (imported in App.tsx)

**Usage Pattern:** Assets are imported as modules in components:
```typescript
import reactLogo from './assets/react.svg'
```

**Notes:** This pattern requires Vite's asset handling. SVGs and images are processed by Vite's bundler.

---

## Component Patterns

### Functional Components
- **App.tsx** demonstrates standard functional component pattern
- Uses React hooks for state management
- Returns JSX with semantic HTML structure

### React Hooks Usage
- **useState:** Used in App.tsx for counter state management
  ```typescript
  const [count, setCount] = useState(0)
  ```
- **Pattern:** Event handlers use functional state update to ensure correct values:
  ```typescript
  onClick={() => setCount((count) => count + 1)}
  ```

### Import Patterns
- **Component imports:** `import App from './App.tsx'`
- **Asset imports:** `import reactLogo from './assets/react.svg'`
- **Style imports:** `import './App.css'` and `import './index.css'`

### Export Patterns
- **Default exports:** Components exported as default
  ```typescript
  export default App
  ```

---

## Styling Patterns

### CSS Architecture
The project uses **plain CSS** (not CSS Modules or CSS-in-JS frameworks).

### Global vs. Component Styles

**Global Styles** (`index.css`)
- CSS custom properties (`:root` variables)
- Base element styling (a, body, h1, button)
- Light/dark mode support via `prefers-color-scheme` media query
- Applied to entire application

**Component Styles** (`App.css`)
- Scoped to `#root` and component-specific classes
- Container styling (max-width, padding, text-align)
- Component-specific classes (`.logo`, `.card`, `.read-the-docs`)
- Animation definitions

### CSS Features Used

**Custom Properties (CSS Variables):**
- `font-family`, `line-height`, `font-weight`
- `color-scheme`, `color`, `background-color`

**Selectors:**
- Element selectors: `body`, `button`, `a`, `h1`
- ID selectors: `#root`
- Class selectors: `.logo`, `.card`, `.read-the-docs`
- Pseudo-selectors: `:hover`, `:focus`, `:focus-visible`
- Nth-of-type: `a:nth-of-type(2)`
- Combinators: `a:nth-of-type(2) .logo`

**Media Queries:**
- `@media (prefers-reduced-motion: no-preference)` - Animation control
- `@media (prefers-color-scheme: light)` - Dark/light mode support

**Transitions & Animations:**
- `transition: filter 300ms` - Smooth hover effects
- `animation: logo-spin infinite 20s linear` - Spinning animation
- `@keyframes logo-spin` - Keyframe animation definition

### Class Naming Convention
- Kebab-case: `.read-the-docs`, `.logo-spin`
- Descriptive: `.card`, `.logo`, `.react`
- Context-specific: `.logo.react` for variant styling

### Color Scheme Support
- Light mode: Light backgrounds, dark text
- Dark mode: Dark backgrounds, light text
- Default: Dark mode (CSS-first approach)
- Override via system preference: `prefers-color-scheme: light`

### Responsive Design
- `min-width: 320px` - Mobile-first minimum width
- `min-height: 100vh` - Full viewport height
- Breakpoint: `@media (prefers-color-scheme: light)`

---

## Development Notes

### Asset Handling
- Assets are imported as modules using Vite's asset import syntax
- SVG files are imported directly: `import svgFile from './path/to/file.svg'`
- Assets are bundled and hashed by Vite for cache busting

### HMR (Hot Module Replacement)
- App.tsx includes comment suggesting HMR testing:
  ```
  Edit src/App.tsx and save to test HMR
  ```
- Vite provides fast HMR for React development

### Type Safety
- All files use TypeScript (`.tsx`, `.ts` extensions)
- Vite type declarations via `vite-env.d.ts`
- StrictMode enabled for development checks

### Browser Support
- System UI font stack for modern browsers
- Fallback fonts: Avenir, Helvetica, Arial, sans-serif
- `-webkit-` and `-moz-` prefixes for compatibility

---

## Adding New Files

When creating new components or styles in `src/`:

1. **Components:** Use `.tsx` extension, export as default or named exports
2. **Styles:** Create `.css` file, import in component file
3. **Assets:** Place in `assets/` directory, import as module in components
4. **Types:** Use `.ts` extension, export types/interfaces as named exports

---

## Key Conventions

| Convention | Example | Notes |
|-----------|---------|-------|
| Component files | `App.tsx`, `*.tsx` | Functional components, PascalCase |
| Style files | `App.css`, `index.css` | Plain CSS, kebab-case selectors |
| Asset imports | `import logo from './assets/react.svg'` | Vite module syntax |
| Exports | `export default App` | Default export for main components |
| State management | `const [count, setCount] = useState(0)` | React hooks pattern |
| Event handlers | `onClick={() => setCount((count) => count + 1)}` | Functional state updates |
