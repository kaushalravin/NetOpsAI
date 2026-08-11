# NetOpsAI Frontend

React/Vite frontend for the NetOpsAI network monitoring system.

## Run

```bash
npm install
npm run dev
```

The UI runs in mock mode by default, so the backend does not need to be running.

## Real API

Create `.env`:

```env
VITE_API_URL=http://localhost:8000/api
VITE_USE_MOCK=false
```

The frontend expects the API contract from the project specification.
## Presentation notes
- Mock mode is enabled by default.
- Live Traffic shows capture rows only while monitoring is active.
- Network Logs supports source-IP/protocol filtering and pagination.
