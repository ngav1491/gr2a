# app/core/ AGENTS.md

## OVERVIEW

Infrastructure layer providing cross-cutting concerns: configuration, storage, logging, authentication, exceptions, and batch processing. All services import from this layer.

## STRUCTURE

```
app/core/
├── config.py       # TOML config with migration and deep merge
├── storage.py      # Async storage abstraction (Local/Redis/MySQL/PostgreSQL)
├── exceptions.py   # AppException hierarchy mapped to OpenAI error format
├── logger.py      # Loguru singleton with JSON file output
├── auth.py        # FastAPI HTTPBearer API key verification
├── batch.py       # Concurrent batch processing with SSE progress
└── response_middleware.py  # Global response shaping
```

## WHERE TO LOOK

| Task | Location | Notes |
|------|----------|-------|
| Config access | `config.py` | `get_config("section.key", default)` |
| Storage operations | `storage.py` | `StorageService` abstract interface |
| Exception handling | `exceptions.py` | `AppException` + `ErrorType` enum |
| Logging setup | `logger.py` | `logger` singleton, do not reconfigure |
| API key auth | `auth.py` | `verify_api_key()` dependency |
| Batch jobs | `batch.py` | `run_batch()` + `BatchTask` for SSE |

## CONVENTIONS

- Config keys use snake_case, sections use dot notation (e.g., `"app.api_key"`)
- Deprecate config keys via `MIGRATION_MAP` in `config.py` `_migrate_deprecated_config`
- Storage backends must implement `StorageBackend` abstract class
- Exceptions map to `ErrorType` enum, get converted to OpenAI format via `error_response()`
- Logger is a Loguru singleton. Configure once at startup, never call `logger.remove()`
- Auth uses FastAPI `Security` dependency with `HTTPBearer` scheme

## ANTI-PATTERNS

- Never call `get_config()` inside hot paths without caching the result
- Never instantiate storage backends directly; use `get_storage_service()` factory
- Never raise bare `Exception` in core layer; raise `AppException` subclasses
- Never configure Loguru after startup (causes duplicate output)
- Never use sync I/O in storage backends; all operations must be async
