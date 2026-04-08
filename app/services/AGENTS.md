# AGENTS.md — app/services/

## OVERVIEW

Service layer for Grok2API. Contains Grok API clients (grok/), reverse-engineered protocol clients (reverse/), token pool management (token/), and Cloudflare refresh (cf_refresh/).

## STRUCTURE

```
services/
├── grok/               # Grok API service implementations
│   ├── services/       # chat, image, video, voice, responses, model
│   ├── batch_services/ # usage, nsfw, assets
│   └── utils/          # upload, stream, retry, cache, locks, tool_call
├── reverse/            # Reverse-engineered protocol clients
│   ├── app_chat.py     # Main /rest/app-chat/conversations reverse
│   ├── ws_livekit.py   # LiveKit voice WebSocket
│   ├── ws_imagine.py   # Image generation WebSocket
│   └── utils/          # headers, retry, websocket, session, statsig
├── token/              # Token pool management
│   ├── manager.py      # TokenManager (pool routing, refresh scheduling)
│   ├── pool.py         # TokenPool (per-pool token state)
│   ├── scheduler.py    # RefreshScheduler (auto-refresh triggers)
│   └── service.py      # TokenService (upstream token operations)
└── cf_refresh/         # Cloudflare clearance refresh
    ├── solver.py       # FlareSolverr integration
    └── scheduler.py    # CF refresh scheduling
```

## WHERE TO LOOK

| Task | Location | Notes |
|------|----------|-------|
| Chat completion | `grok/services/chat.py` | Core async streaming, tool calls |
| Image/video gen | `grok/services/image.py`, `video.py` | WebSocket streaming |
| Token pool | `token/manager.py`, `pool.py` | Multi-worker sync, auto-refresh |
| Protocol reverse | `reverse/app_chat.py` | Main Grok REST protocol |
| Voice via LiveKit | `reverse/ws_livekit.py` | WebSocket voice streaming |
| CF clearance | `cf_refresh/solver.py` | FlareSolverr integration |

## CONVENTIONS

- **Imports**: Absolute from `app.` namespace (e.g., `from app.services.grok.utils.retry import ...`)
- **Async**: All I/O-bound operations use `async/await`. Never use `sync` requests in service layer
- **Docstrings**: Vietnamese for comments, English for code symbols
- **HTTP**: Use `curl_cffi` for TLS fingerprint impersonation (chrome136)
- **WebSocket**: Use `reverse/utils/websocket.py` helpers for framing
- **Retries**: `reverse/utils/retry.py` provides `retry_on_status` decorator for transient errors
- **Logging**: Use `app.core.logger` logger instance per module

## ANTI-PATTERNS

- **Never**: Call `requests` (sync) in service layer. Use `curl_cffi.requests.AsyncSession`
- **Never**: Block the event loop with sync I/O or `time.sleep`. Use `asyncio.sleep`
- **Never**: Hardcode token values. Always route through `TokenManager`
- **Never**: Import `app.core.config` directly in `__init__.py`. Use lazy imports to avoid circular deps
- **Never**: Catch generic `Exception`. Catch specific errors (`RequestsError`, `UpstreamException`)
