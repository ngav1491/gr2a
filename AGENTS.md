# Grok2API Project Knowledge Base

**Generated:** 2026-04-07
**Commit:** 86a8ba9
**Branch:** master

## OVERVIEW

Grok2API is a FastAPI application that reverse-engineers Grok (xAI) web protocols to provide OpenAI-compatible API endpoints. Supports streaming chat, image generation/editing, video generation, NSFW workflows, voice via LiveKit, and automatic token pool management with multi-worker synchronization.

## STRUCTURE

```
grok2api/
├── main.py                 # FastAPI entry, lifespan, router registration
├── app/
│   ├── api/v1/            # OpenAI-compatible endpoints
│   ├── core/              # Auth, config, storage, exceptions
│   ├── services/grok/     # Grok service layer + utils
│   ├── services/reverse/  # Reverse-engineered protocols
│   ├── services/token/    # Token pool + refresh scheduler
│   └── static/            # Frontend pages (PWA)
├── config.defaults.toml   # 193-line default configuration
├── pyproject.toml         # Python 3.13+, uv package manager
└── package.json           # Frontend build (esbuild, vitest)
```

## WHERE TO LOOK

| Task | Location | Notes |
|------|----------|-------|
| API routes | `app/api/v1/` | OpenAI-compatible endpoints |
| Grok chat/image/video | `app/services/grok/services/` | Service implementations |
| Reverse protocols | `app/services/reverse/` | WebSocket + HTTP reverse engineering |
| Token management | `app/services/token/` | Pool, scheduler, refresh |
| Config system | `app/core/config.py` | TOML-based with migration |
| Storage backends | `app/core/storage.py` | Local/Redis/MySQL/PostgreSQL |
| Frontend | `app/static/public/` | PWA pages, workbenches |
| Admin UI | `app/static/admin/` | Token/cache/config mgmt |

## CODE MAP

Key symbols by centrality:

| Symbol | Type | Location | Refs | Role |
|--------|------|----------|------|------|
| Config | class | app/core/config.py | 50+ | Global config with TOML migration |
| chat.Completion | async def | app/services/grok/services/chat.py | 20+ | Core chat completion service |
| UploadService | class | app/services/grok/utils/upload.py | 15+ | Asset upload handling |
| get_token_manager | def | app/services/token/manager.py | 10+ | Token pool access |
| AppChatReverse | class | app/services/reverse/app_chat.py | 8 | Main Grok protocol client |

## CONVENTIONS

- **Language:** Vietnamese for docstrings/comments, English for code
- **Config:** TOML format, keys use snake_case, sections use dot notation
- **Async:** Heavy use of `async/await` for I/O-bound operations
- **Exceptions:** Custom `AppException` hierarchy in `app/core/exceptions.py`
- **Logging:** Loguru-based with JSON file output support
- **Storage:** Pluggable backend pattern (Local/Redis/MySQL/PostgreSQL)
- **Imports:** Absolute imports from `app.` namespace

## ANTI-PATTERNS (THIS PROJECT)

- **Never:** Rename config keys, endpoint paths, or storage keys when localizing
- **Never:** Change runtime behavior during translation
- **Never:** Use word-for-word translation — prefer natural phrasing
- **Must:** Keep terminology consistent across locale files, docs, and comments
- **Must:** Run lints (ruff) on touched Python files
- **Must:** Run vitest on touched frontend JS files

## UNIQUE STYLES

**Reverse-Engineering Pattern:**
- `app/services/reverse/` contains protocol clients for Grok's internal APIs
- Uses `curl_cffi` for TLS fingerprint impersonation (chrome136)
- WebSocket streaming for real-time image/video generation
- FlareSolverr integration for Cloudflare clearance

**Token Pool Pattern:**
- Automatic refresh: basic every 8h, super every 2h
- Multi-worker sync via external storage (Redis/MySQL/PostgreSQL)
- Rate limit handling with automatic token rotation
- Per-model routing with fallback chains

**Tool Calling Pattern:**
- **MUST** output `<tool_call>` block with JSON `"name"` and `"arguments"`
- **MUST** call tools when `tool_choice == "required"`
- **DO NOT** add conversational filler — output `<tool_call>` FAST AND ONLY
- **DO NOT** call tools when task complete — answer directly

## COMMANDS

```bash
# Development (requires Python 3.13+, uv)
uv sync
uv run main.py

# Testing
vitest run app/static/public/src/chat/__tests__

# Build frontend
bun run build:chat

# Docker (recommended for production)
docker compose up -d

# Linting
ruff check .
ruff format .
```

## NOTES

- **Storage Warning:** Vercel/Render local storage is ephemeral — use Redis/MySQL/PostgreSQL
- **Proxy:** Cloudflare clearance auto-refresh via `FLARESOLVERR_URL`
- **Frontend:** Enable with `PUBLIC_ENABLED=true` + set `PUBLIC_KEY`
- **Admin:** Default password is `grok2api` — change immediately via `app.app_key`
- **Image Tags:** External `@Image 1`, internal `[[IMAGE_TAG_1]]` during prompt enhancement
