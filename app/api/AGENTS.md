# API Layer (app/api/)

## OVERVIEW

OpenAI-compatible REST API layer. Public endpoints via `public_key`, admin endpoints via `app_key`. HTML page routes served from `pages/`.

## STRUCTURE

```
app/api/
├── v1/                    # Core OpenAI-compatible REST endpoints
│   ├── chat.py            # /chat/completions (core, handles all model types)
│   ├── image.py           # /images/* endpoints
│   ├── video.py           # /videos/* endpoints
│   ├── video_api.py       # Alternative video endpoints
│   ├── files.py           # /files/* endpoints
│   ├── models.py          # /models/* endpoints
│   ├── nsfw.py            # NSFW-specific endpoints
│   ├── response.py        # Shared response helpers
│   ├── public_api/        # Public endpoints (public_key auth)
│   │   ├── chat.py        # /chat/completions wrapper
│   │   ├── imagine.py     # /v1/imagine endpoint
│   │   ├── video.py       # /v1/video endpoint
│   │   ├── prompt.py      # Prompt enhancement
│   │   └── voice.py       # Voice/LiveKit endpoints
│   └── admin_api/         # Admin endpoints (app_key auth)
│       ├── cache.py       # Cache management
│       ├── config.py     # Config management
│       └── token.py      # Token pool management
└── pages/                 # HTML frontend routes
    ├── public.py          # Public page routes
    ├── admin.py           # Admin page routes
    └── embedded_assets.py # Asset serving
```

## WHERE TO LOOK

| Task | Location | Notes |
|------|----------|-------|
| Main chat completion logic | `v1/chat.py` | 1056 lines, handles chat/image/video/tool calls |
| Public chat endpoint | `v1/public_api/chat.py` | Wraps chat.py with public_key auth |
| Admin cache management | `v1/admin_api/cache.py` | Local + online cache operations |
| Request/response models | `v1/chat.py` (classes) | Pydantic models defined inline |
| Auth decorators | `app/core/auth.py` | `verify_public_key`, `verify_app_key` |
| HTML page serving | `pages/public.py`, `pages/admin.py` | FastAPI route handlers |

## CONVENTIONS

- **Auth:** Use `Depends(verify_public_key)` for public routes, `Depends(verify_app_key)` for admin routes
- **Request models:** Inline Pydantic classes (e.g., `ChatCompletionRequest`, `MessageItem`)
- **Router tags:** `@router.post("/path", tags=["Category"])`
- **Response:** Return `StreamingResponse` for streams, `JSONResponse` for dicts
- **Error handling:** Business errors wrapped as 200 ChatCompletion responses for video endpoint
- **Validation:** Raise `ValidationException` with `param` and `code` fields
- **Imports:** Absolute from `app.` namespace

## ANTI-PATTERNS

- Never bypass auth: `public_api/` and `admin_api/` wrappers exist for a reason
- Never return raw dicts from endpoints without wrapping in `JSONResponse`
- Never skip `aclose()` on async streams when handling client disconnects
- Never validate tokens directly in API layer; delegate to `TokenManager`
