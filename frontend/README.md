# NeuroPilot Frontend

## Quick Start

```bash
# Install dependencies
npm install

# Run development server
npm run dev
```

The app runs on [http://localhost:3000](http://localhost:3000) and proxies
API calls to the backend at `http://localhost:8000`.

## Structure

```
src/
├── app/
│   ├── globals.css     # Tailwind base + custom tokens
│   ├── layout.tsx      # Root layout (dark mode)
│   └── page.tsx        # Main dashboard (orchestrates panels)
├── components/
│   ├── ChatPanel.tsx   # Input + history sidebar
│   ├── ReasoningTrace  # Real-time reasoning steps
│   ├── ToolLogs        # Tool execution log panel
│   ├── FinalAnswer     # Result card with download
│   └── ProgressBar     # Step progress indicator
└── lib/
    ├── api.ts          # Typed API client
    ├── types.ts        # Shared TypeScript types
    └── utils.ts        # cn(), formatMs(), etc.
```
