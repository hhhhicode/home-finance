<!-- Parent: ../AGENTS.md -->
<!-- Generated: 2026-02-05 | Updated: 2026-02-05 -->

# assets

## Purpose

정적 자산 파일 (이미지, 아이콘, SVG 등)을 저장하는 디렉토리. Vite 빌드 시 자동으로 번들링되며, 해시된 파일명으로 캐시 최적화됨.

## Key Files

| File | Description |
|------|-------------|
| `react.svg` | React 로고 SVG (기본 템플릿 파일) |

## For AI Agents

### Working In This Directory

- 이미지/아이콘 파일 추가 시 이 디렉토리 사용
- SVG 파일 권장 (확장성, 작은 용량)
- 파일명은 kebab-case 사용 (예: `user-avatar.svg`)

### Import Pattern

```tsx
// Vite에서 자산 import
import reactLogo from './assets/react.svg';

// 컴포넌트에서 사용
<img src={reactLogo} alt="React logo" />
```

### Supported Formats

| Format | Use Case |
|--------|----------|
| `.svg` | 아이콘, 로고 (권장) |
| `.png` | 래스터 이미지, 스크린샷 |
| `.jpg` | 사진 |
| `.webp` | 최적화된 이미지 |

## Dependencies

### Internal
- `src/App.tsx` - 자산 파일 사용

### Build Tool
- Vite - 자산 번들링 및 최적화

<!-- MANUAL: -->
