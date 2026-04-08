# Runtime Stability Hardening Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reduce runtime failure risk in the FastAPI Grok2API service by hardening critical request paths, storage/config failure handling, token persistence, health signaling, and startup/shutdown behavior.

**Architecture:** Start by locking down the infrastructure contracts that everything else depends on: storage return shapes, config failure policy, token persistence, worker-safety, and health/readiness endpoints. Then tighten the highest-risk API/runtime contracts in chat/image/video/NSFW flows, followed by targeted refactoring of `app/services/grok/services/chat.py` and new integration/smoke tests to keep future changes safe.

**Tech Stack:** FastAPI, Python 3.13, Pydantic, async storage backends (Local/Redis/MySQL/PostgreSQL), pytest-style Python tests, ruff, workspace diagnostics.

---

## File Structure Map

- `main.py`: application lifespan, scheduler startup/shutdown, root-level worker safety checks, router registration.
- `app/core/config.py`: config loading, migration, fail-fast vs degraded-mode behavior, runtime config integrity checks.
- `app/core/storage.py`: storage backend contracts, lock behavior, backend return normalization, connectivity checks.
- `app/core/exceptions.py`: exception types reused by readiness/degraded-mode signaling if needed.
- `app/api/v1/chat.py`: top-level OpenAI-compatible chat endpoint handling chat/image/video branches.
- `app/api/v1/image.py`: image endpoint validation and response contract cleanup.
- `app/api/v1/video_api.py`: video endpoint contract cleanup for stream vs dict responses.
- `app/api/v1/nsfw.py`: batch orchestration and failure isolation behavior.
- `app/api/health.py`: new dedicated liveness/readiness router.
- `app/services/grok/services/chat.py`: chat orchestration, stream handling, token usage accounting, refactor target.
- `app/services/grok/services/image.py`: image generation response contract alignment if tests reveal shared issues.
- `app/services/grok/services/video.py`: concurrency/semaphore behavior if touched by contract fixes.
- `app/services/token/manager.py`: token persistence, shutdown flush, save error handling, stale reload safety.
- `app/services/token/scheduler.py`: refresh scheduler safety and flush coordination.
- `app/services/cf_refresh/scheduler.py`: background task startup, retry/backoff, observability state.
- `app/services/cf_refresh/solver.py`: retryable CF challenge flow, timeout/error visibility.
- `tests/test_config_failure_modes.py`: config/storage failure-mode tests.
- `tests/test_storage_contracts.py`: backend contract normalization tests.
- `tests/test_token_manager_persistence.py`: token save/flush/reload tests.
- `tests/test_health_endpoints.py`: `/health` and `/ready` behavior tests.
- `tests/test_chat_contracts.py`: chat/image/video contract regression tests.
- `tests/test_lifespan_startup_shutdown.py`: startup/shutdown and worker-safety smoke tests.

## Phasing Summary

1. **Phase 1 — Infrastructure hardening:** storage/config contracts, token persistence, worker safety, health/readiness.
2. **Phase 2 — Critical API/runtime contracts:** fix request/response ambiguity in chat/image/video/NSFW.
3. **Phase 3 — Refactor + observability:** reduce `chat.py` complexity and harden `cf_refresh`.
4. **Phase 4 — Verification:** smoke/integration coverage across startup/shutdown and persistence.

## Dependencies

- Task 1 must land before Tasks 2, 3, 4, and 8 because tests and readiness checks need stable storage/config contracts.
- Task 2 should land before Task 6 because readiness should reflect real degradation semantics.
- Task 3 should land before Task 8 because shutdown smoke tests depend on explicit flush behavior.
- Task 4 should land before Task 8 because startup smoke tests need the multi-worker guard.
- Task 5 should land before Task 8 because smoke tests need concrete endpoints.
- Task 6 should land before Task 7 because `chat.py` refactor is safer once behavioral tests exist.
- Task 9 can run after Tasks 2, 3, 5, and 7.

## Risk Notes

- **Highest operational risk:** changing config failure semantics can accidentally block valid startup paths; tests must pin the intended degraded vs fail-fast behavior before implementation.
- **Highest regression risk:** refactoring `app/services/grok/services/chat.py` can break stream/non-stream parity; keep behavior-preserving extraction only after contract tests exist.
- **Deployment risk:** blocking local storage with multi-worker will change startup behavior intentionally; update the user-facing error/warning text carefully.
- **Observability risk:** adding readiness logic that reaches too far upstream can make the service flap; keep `/ready` focused on local dependencies (config, storage, token manager, optional CF state only when enabled).

### Task 1: Normalize storage return contracts

**Files:**
- Modify: `app/core/storage.py`
- Test: `tests/test_storage_contracts.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_storage_contracts.py` with explicit assertions that storage loaders return stable shapes instead of `None`.

```python
import pytest

from app.core.storage import LocalStorage


@pytest.mark.asyncio
async def test_local_storage_loaders_return_empty_dict_for_missing_files(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    storage = LocalStorage()

    assert await storage.load_config() == {}
    assert await storage.load_tokens() == {}
```

Add backend-focused unit tests for Redis/SQL helper methods by patching their client calls to return empty payloads and asserting `{}` instead of `None`.

```python
@pytest.mark.asyncio
async def test_redis_storage_returns_empty_dict_when_hash_empty(monkeypatch):
    class FakeRedis:
        async def hgetall(self, _):
            return {}

    from app.core.storage import RedisStorage

    storage = object.__new__(RedisStorage)
    storage.redis = FakeRedis()
    storage.config_key = "cfg"

    assert await storage.load_config() == {}
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_storage_contracts.py -q`

Expected: FAIL because current Redis/SQL loaders return `None` on empty or failed reads.

- [ ] **Step 3: Implement the minimal contract normalization**

Update `app/core/storage.py` so every `load_config()` and `load_tokens()` path returns a dictionary shape.

```python
if not raw_data:
    return {}
```

```python
except Exception as e:
    logger.error(f"RedisStorage: Tai cau hinh that bai: {e}")
    return {}
```

Apply the same rule consistently to Redis and SQL backends and adjust type hints to match the real return type.

- [ ] **Step 4: Run verification**

Run: `pytest tests/test_storage_contracts.py -q`

Expected: PASS

Run: `ruff check app/core/storage.py tests/test_storage_contracts.py`

Expected: `All checks passed!`

- [ ] **Step 5: Commit**

```bash
git add app/core/storage.py tests/test_storage_contracts.py
git commit -m "fix: normalize storage loader return contracts"
```

### Task 2: Make config loading fail-fast or explicitly degraded

**Files:**
- Modify: `app/core/config.py`
- Modify: `app/core/exceptions.py`
- Test: `tests/test_config_failure_modes.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_config_failure_modes.py` that distinguishes acceptable fallback from invalid silent startup.

```python
import pytest

from app.core.config import Config


@pytest.mark.asyncio
async def test_config_load_marks_state_degraded_when_storage_read_fails(monkeypatch):
    cfg = Config()

    class BrokenStorage:
        async def load_config(self):
            raise RuntimeError("storage offline")

        @pytest.mark.asyncio
        async def save_config(self, data):
            raise AssertionError("save_config should not be called")

    monkeypatch.setattr("app.core.config.get_storage", lambda: BrokenStorage())

    await cfg.load()

    assert cfg.runtime_status()["state"] == "degraded"
    assert "storage offline" in cfg.runtime_status()["reason"]
```

Add a second test that critical config validation raises instead of silently continuing.

```python
@pytest.mark.asyncio
async def test_config_load_raises_when_required_sections_missing(monkeypatch):
    cfg = Config()
    monkeypatch.setattr("app.core.config._load_defaults", lambda: {})

    with pytest.raises(RuntimeError):
        await cfg.load()
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_config_failure_modes.py -q`

Expected: FAIL because `Config` currently drops to `{}` without an inspectable degraded state or startup exception.

- [ ] **Step 3: Implement minimal degraded-state support**

Add tracked runtime state to `Config` and validate critical defaults after merge.

```python
class Config:
    def __init__(self):
        self._config = {}
        self._runtime_state = {"state": "starting", "reason": ""}

    def runtime_status(self) -> Dict[str, str]:
        return dict(self._runtime_state)
```

```python
except Exception as e:
    logger.error(f"Error loading config: {e}")
    self._runtime_state = {"state": "degraded", "reason": str(e)}
    if not self._defaults:
        raise RuntimeError("Config defaults unavailable") from e
    self._config = deepcopy(self._defaults)
```

Keep the policy simple: missing defaults is fatal, storage read failure becomes explicit degraded mode using defaults.

- [ ] **Step 4: Run verification**

Run: `pytest tests/test_config_failure_modes.py -q`

Expected: PASS

Run: `ruff check app/core/config.py app/core/exceptions.py tests/test_config_failure_modes.py`

Expected: `All checks passed!`

- [ ] **Step 5: Commit**

```bash
git add app/core/config.py app/core/exceptions.py tests/test_config_failure_modes.py
git commit -m "fix: expose explicit config degraded state"
```

### Task 3: Guarantee token persistence and shutdown flush

**Files:**
- Modify: `app/services/token/manager.py`
- Modify: `app/services/token/scheduler.py`
- Modify: `main.py`
- Test: `tests/test_token_manager_persistence.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_token_manager_persistence.py` for explicit flush behavior and save-failure visibility.

```python
import pytest

from app.services.token.manager import TokenManager


@pytest.mark.asyncio
async def test_flush_pending_waits_for_debounced_save(monkeypatch):
    manager = TokenManager()
    manager._dirty = True
    called = []

    async def fake_save():
        called.append("save")

    manager._save = fake_save

    await manager.flush_pending()

    assert called == ["save"]
    assert manager._dirty is False
```

Add a second test proving repeated save failures are surfaced.

```python
@pytest.mark.asyncio
async def test_save_failure_sets_persistence_error(monkeypatch):
    manager = TokenManager()

    async def broken_save_tokens(_data):
        raise RuntimeError("redis unavailable")

    class BrokenStorage:
        async def acquire_lock(self, *_args, **_kwargs):
            class _Ctx:
                async def __aenter__(self):
                    return None
                async def __aexit__(self, exc_type, exc, tb):
                    return False
            return _Ctx()

        save_tokens = broken_save_tokens

    monkeypatch.setattr("app.services.token.manager.get_storage", lambda: BrokenStorage())

    await manager._save()

    assert manager.last_persist_error == "redis unavailable"
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_token_manager_persistence.py -q`

Expected: FAIL because `flush_pending()` and `last_persist_error` do not exist.

- [ ] **Step 3: Implement the persistence controls**

Add explicit flush and persistence status tracking in `app/services/token/manager.py`.

```python
class TokenManager:
    def __init__(self):
        self.last_persist_error: str | None = None

    async def flush_pending(self):
        if self._save_task and not self._save_task.done():
            await self._save_task
        elif self._dirty:
            self._dirty = False
            await self._save()
```

```python
except Exception as e:
    self.last_persist_error = str(e)
    logger.error(f"Failed to save tokens: {e}")
    raise
```

Then update `main.py` shutdown to flush pending token state before closing storage.

```python
token_manager = await get_token_manager()
await token_manager.flush_pending()
```

- [ ] **Step 4: Run verification**

Run: `pytest tests/test_token_manager_persistence.py -q`

Expected: PASS

Run: `ruff check app/services/token/manager.py app/services/token/scheduler.py main.py tests/test_token_manager_persistence.py`

Expected: `All checks passed!`

- [ ] **Step 5: Commit**

```bash
git add app/services/token/manager.py app/services/token/scheduler.py main.py tests/test_token_manager_persistence.py
git commit -m "fix: flush token state before shutdown"
```

### Task 4: Block unsafe multi-worker local-storage deployments

**Files:**
- Modify: `main.py`
- Modify: `app/core/storage.py`
- Test: `tests/test_lifespan_startup_shutdown.py`

- [ ] **Step 1: Write the failing test**

Add a startup-policy test for local storage plus multiple workers.

```python
import pytest

from main import _validate_worker_storage_mode


def test_local_storage_with_multiple_workers_is_rejected():
    with pytest.raises(RuntimeError, match="local storage does not support multiple workers"):
        _validate_worker_storage_mode(storage_type="local", workers=2)
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `pytest tests/test_lifespan_startup_shutdown.py::test_local_storage_with_multiple_workers_is_rejected -q`

Expected: FAIL because the validation helper does not exist.

- [ ] **Step 3: Implement the validation helper**

Add an isolated helper in `main.py` and call it from CLI startup before `uvicorn.run(...)`.

```python
def _validate_worker_storage_mode(storage_type: str, workers: int) -> None:
    if storage_type == "local" and workers > 1:
        raise RuntimeError("local storage does not support multiple workers; use redis/mysql/postgresql or set workers=1")
```

Call it with the configured backend type before the final server boot.

```python
_validate_worker_storage_mode(os.getenv("SERVER_STORAGE_TYPE", "local"), workers)
```

- [ ] **Step 4: Run verification**

Run: `pytest tests/test_lifespan_startup_shutdown.py::test_local_storage_with_multiple_workers_is_rejected -q`

Expected: PASS

Run: `ruff check main.py tests/test_lifespan_startup_shutdown.py`

Expected: `All checks passed!`

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_lifespan_startup_shutdown.py
git commit -m "fix: reject multi-worker local storage deployments"
```

### Task 5: Add liveness and readiness endpoints

**Files:**
- Create: `app/api/health.py`
- Modify: `main.py`
- Test: `tests/test_health_endpoints.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_health_endpoints.py` to pin the endpoint contracts.

```python
from fastapi.testclient import TestClient

from main import app


def test_health_endpoint_returns_ok():
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

```python
def test_ready_endpoint_reports_degraded_config(monkeypatch):
    from app.core.config import config

    monkeypatch.setattr(config, "runtime_status", lambda: {"state": "degraded", "reason": "storage offline"})
    client = TestClient(app)
    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["status"] == "degraded"
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_health_endpoints.py -q`

Expected: FAIL because `/health` and `/ready` do not exist.

- [ ] **Step 3: Implement the router**

Create `app/api/health.py` with simple liveness and dependency-aware readiness.

```python
from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.config import config

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.get("/ready")
async def ready():
    state = config.runtime_status()
    if state["state"] != "ready":
        return JSONResponse(status_code=503, content={"status": state["state"], "reason": state["reason"]})
    return {"status": "ready"}
```

Register the router in `main.py`.

```python
from app.api.health import router as health_router
app.include_router(health_router)
```

- [ ] **Step 4: Run verification**

Run: `pytest tests/test_health_endpoints.py -q`

Expected: PASS

Run: `ruff check app/api/health.py main.py tests/test_health_endpoints.py`

Expected: `All checks passed!`

- [ ] **Step 5: Commit**

```bash
git add app/api/health.py main.py tests/test_health_endpoints.py
git commit -m "feat: add health and readiness endpoints"
```

### Task 6: Lock down chat/image/video/NSFW runtime contracts

**Files:**
- Modify: `app/api/v1/chat.py`
- Modify: `app/api/v1/image.py`
- Modify: `app/api/v1/video_api.py`
- Modify: `app/api/v1/nsfw.py`
- Modify: `app/services/grok/services/chat.py`
- Test: `tests/test_chat_contracts.py`

- [ ] **Step 1: Write the failing tests**

Create regression tests for the specific contract failures already observed in diagnostics.

```python
import pytest

from app.api.v1.chat import _build_streaming_response


@pytest.mark.asyncio
async def test_stream_builder_accepts_async_generator_only():
    async def fake_stream():
        yield "data: hello\n\n"

    response = _build_streaming_response(fake_stream(), req=None, model="grok-4")

    assert response.media_type == "text/event-stream"
```

Add route-level tests proving video concurrent mode does not treat async results like dicts and that image helpers only receive list payloads.

```python
@pytest.mark.asyncio
async def test_video_concurrent_branch_rejects_streaming_results(monkeypatch):
    from app.api.v1.chat import chat_completions, ChatCompletionRequest, MessageItem, VideoConfig

    async def fake_video(*_args, **_kwargs):
        async def _stream():
            yield "data: nope\n\n"
        return _stream()

    monkeypatch.setattr("app.api.v1.chat.VideoService.completions", fake_video)

    request = ChatCompletionRequest(
        model="video-model",
        messages=[MessageItem(role="user", content="make a video")],
        stream=False,
        video_config=VideoConfig(n=2),
    )

    response = await chat_completions(request, raw_request=None)
    assert response.status_code == 200
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_chat_contracts.py -q`

Expected: FAIL because current branches mix async-generator and dict/list assumptions.

- [ ] **Step 3: Implement minimal contract guards**

In `app/api/v1/chat.py`, split the video/image/chat branches into helper functions with strict return types.

```python
def _ensure_dict_result(result: Any, *, param: str) -> Dict[str, Any]:
    if not isinstance(result, dict):
        raise ValidationException(message="Expected non-stream response payload", param=param, code="invalid_response_type")
    return result
```

```python
def _ensure_image_list(images: Any) -> List[str]:
    if not isinstance(images, list):
        raise ValidationException(message="Expected image list payload", param="messages", code="invalid_image_payload")
    return images
```

In `app/services/grok/services/chat.py`, stop silently swallowing token usage persistence failures and funnel them through the new persistence status field instead of ambiguous warnings.

- [ ] **Step 4: Run verification**

Run: `pytest tests/test_chat_contracts.py -q`

Expected: PASS

Run: `ruff check app/api/v1/chat.py app/api/v1/image.py app/api/v1/video_api.py app/api/v1/nsfw.py app/services/grok/services/chat.py tests/test_chat_contracts.py`

Expected: `All checks passed!`

Run: `python -m pytest tests/test_phase2_retry.py tests/test_nsfw_chain_retry.py tests/test_set_birth_retry.py -q`

Expected: PASS, proving existing retry behavior was preserved.

- [ ] **Step 5: Commit**

```bash
git add app/api/v1/chat.py app/api/v1/image.py app/api/v1/video_api.py app/api/v1/nsfw.py app/services/grok/services/chat.py tests/test_chat_contracts.py
git commit -m "fix: tighten chat and media runtime contracts"
```

### Task 7: Reduce `app/services/grok/services/chat.py` complexity

**Files:**
- Modify: `app/services/grok/services/chat.py`
- Create: `app/services/grok/services/chat_request.py`
- Create: `app/services/grok/services/chat_result.py`
- Test: `tests/test_chat_contracts.py`

- [ ] **Step 1: Write the failing structural tests**

Extend `tests/test_chat_contracts.py` so behavior is pinned before extraction.

```python
@pytest.mark.asyncio
async def test_chat_openai_returns_tuple_of_response_stream_flag_and_model(monkeypatch):
    from app.services.grok.services.chat import GrokChatService

    async def fake_chat(**_kwargs):
        async def _stream():
            yield "data: ok\n\n"
        return _stream()

    service = GrokChatService()
    monkeypatch.setattr(service, "chat", fake_chat)

    response, is_stream, model = await service.chat_openai(
        token="t",
        model="grok-4",
        messages=[{"role": "user", "content": "hi"}],
        stream=True,
    )

    assert is_stream is True
    assert model == "grok-4"
    assert response is not None
```

- [ ] **Step 2: Run the tests to verify they fail if extraction changes behavior**

Run: `pytest tests/test_chat_contracts.py -q`

Expected: PASS before refactor; this is the protection baseline for the extraction.

- [ ] **Step 3: Extract helpers without changing behavior**

Move request preparation and result finalization into focused modules.

```python
# app/services/grok/services/chat_request.py
def build_model_config_override(temperature: float, top_p: float, reasoning_effort: str | None) -> dict[str, Any]:
    config = {"temperature": temperature, "topP": top_p}
    if reasoning_effort is not None:
        config["reasoningEffort"] = reasoning_effort
    return config
```

```python
# app/services/grok/services/chat_result.py
async def record_token_usage(token_mgr, token: str, model: str) -> None:
    model_info = ModelService.get(model)
    effort = EffortType.HIGH if (model_info and model_info.cost.value == "high") else EffortType.LOW
    await token_mgr.consume(token, effort)
```

Refactor `chat.py` to call these helpers and reduce nested branching, but do not change the external function signatures.

- [ ] **Step 4: Run verification**

Run: `pytest tests/test_chat_contracts.py tests/test_phase2_retry.py tests/test_nsfw_chain_retry.py tests/test_set_birth_retry.py -q`

Expected: PASS

Run: `ruff check app/services/grok/services/chat.py app/services/grok/services/chat_request.py app/services/grok/services/chat_result.py`

Expected: `All checks passed!`

- [ ] **Step 5: Commit**

```bash
git add app/services/grok/services/chat.py app/services/grok/services/chat_request.py app/services/grok/services/chat_result.py tests/test_chat_contracts.py
git commit -m "refactor: split chat request and result helpers"
```

### Task 8: Add startup/shutdown smoke tests

**Files:**
- Modify: `tests/test_lifespan_startup_shutdown.py`
- Modify: `main.py`
- Test: `tests/test_lifespan_startup_shutdown.py`

- [ ] **Step 1: Write the failing smoke tests**

Create startup/shutdown tests that verify scheduler startup, token flush, and graceful stop.

```python
import pytest

from main import create_app


@pytest.mark.asyncio
async def test_lifespan_starts_and_stops_without_leaking_background_tasks(monkeypatch):
    app = create_app()
    events = []

    monkeypatch.setattr("app.services.cf_refresh.start", lambda: events.append("cf_start"))
    monkeypatch.setattr("app.services.cf_refresh.stop", lambda: events.append("cf_stop"))

    async with app.router.lifespan_context(app):
        assert "cf_start" in events

    assert "cf_stop" in events
```

Add a second test proving token flush is awaited during shutdown.

```python
@pytest.mark.asyncio
async def test_lifespan_flushes_token_manager_before_storage_close(monkeypatch):
    order = []

    class FakeTokenManager:
        async def flush_pending(self):
            order.append("flush")

    class FakeStorage:
        async def close(self):
            order.append("close")

    monkeypatch.setattr("app.services.token.manager.get_token_manager", lambda: FakeTokenManager())
    monkeypatch.setattr("app.core.storage.StorageFactory._instance", FakeStorage())

    app = create_app()
    async with app.router.lifespan_context(app):
        pass

    assert order == ["flush", "close"]
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_lifespan_startup_shutdown.py -q`

Expected: FAIL until shutdown ordering and helper boundaries are explicit.

- [ ] **Step 3: Implement minimal lifespan hooks**

If needed, extract small helpers in `main.py` so startup/shutdown ordering is testable.

```python
async def _shutdown_runtime(refresh_enabled: bool) -> None:
    from app.services.cf_refresh import stop as cf_refresh_stop
    from app.services.token.manager import get_token_manager
    from app.core.storage import StorageFactory

    cf_refresh_stop()
    token_manager = await get_token_manager()
    await token_manager.flush_pending()
    if StorageFactory._instance:
        await StorageFactory._instance.close()
```

- [ ] **Step 4: Run verification**

Run: `pytest tests/test_lifespan_startup_shutdown.py -q`

Expected: PASS

Run: `ruff check main.py tests/test_lifespan_startup_shutdown.py`

Expected: `All checks passed!`

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_lifespan_startup_shutdown.py
git commit -m "test: cover startup and shutdown smoke flows"
```

### Task 9: Harden `cf_refresh` retry and observability

**Files:**
- Modify: `app/services/cf_refresh/scheduler.py`
- Modify: `app/services/cf_refresh/solver.py`
- Modify: `app/services/cf_refresh/__init__.py`
- Test: `tests/test_lifespan_startup_shutdown.py`

- [ ] **Step 1: Write the failing tests**

Add focused tests for retry state and safe task startup.

```python
import pytest

from app.services.cf_refresh import scheduler


@pytest.mark.asyncio
async def test_cf_refresh_start_uses_running_loop(monkeypatch):
    created = []

    class FakeLoop:
        def create_task(self, coro):
            created.append(coro)
            class FakeTask:
                def cancel(self):
                    return None
            return FakeTask()

    monkeypatch.setattr(asyncio, "get_running_loop", lambda: FakeLoop())
    scheduler._task = None
    scheduler.start()

    assert len(created) == 1
```

```python
@pytest.mark.asyncio
async def test_refresh_once_records_failure_reason(monkeypatch):
    monkeypatch.setattr("app.services.cf_refresh.scheduler.solve_cf_challenge", lambda: None)
    scheduler._state = {"last_error": "", "consecutive_failures": 0}

    result = await scheduler.refresh_once()

    assert result is False
    assert scheduler._state["consecutive_failures"] == 1
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `pytest tests/test_lifespan_startup_shutdown.py -q`

Expected: FAIL because `start()` uses `get_event_loop()` and no `_state` exists.

- [ ] **Step 3: Implement minimal hardening**

In `app/services/cf_refresh/scheduler.py`, switch to `asyncio.get_running_loop()`, add in-memory scheduler state, and retry with capped backoff.

```python
_state = {"last_error": "", "last_success_at": 0.0, "consecutive_failures": 0}
```

```python
def start():
    global _task
    if _task is not None:
        return
    loop = asyncio.get_running_loop()
    _task = loop.create_task(_scheduler_loop())
```

```python
if not result:
    _state["consecutive_failures"] += 1
    _state["last_error"] = "failed to obtain cf_clearance"
```

Keep retry local to the refresh path; do not let `/ready` depend on CF unless the feature is enabled.

- [ ] **Step 4: Run verification**

Run: `pytest tests/test_lifespan_startup_shutdown.py -q`

Expected: PASS

Run: `ruff check app/services/cf_refresh/scheduler.py app/services/cf_refresh/solver.py app/services/cf_refresh/__init__.py`

Expected: `All checks passed!`

- [ ] **Step 5: Commit**

```bash
git add app/services/cf_refresh/scheduler.py app/services/cf_refresh/solver.py app/services/cf_refresh/__init__.py tests/test_lifespan_startup_shutdown.py
git commit -m "fix: harden cf refresh retries and state tracking"
```

## Final Verification Checklist

- [ ] Run: `pytest tests/test_storage_contracts.py tests/test_config_failure_modes.py tests/test_token_manager_persistence.py tests/test_health_endpoints.py tests/test_chat_contracts.py tests/test_lifespan_startup_shutdown.py tests/test_phase2_retry.py tests/test_nsfw_chain_retry.py tests/test_set_birth_retry.py -q`
Expected: all tests pass.

- [ ] Run: `ruff check main.py app/core/config.py app/core/storage.py app/api/health.py app/api/v1/chat.py app/api/v1/image.py app/api/v1/video_api.py app/api/v1/nsfw.py app/services/token/manager.py app/services/token/scheduler.py app/services/grok/services/chat.py app/services/grok/services/chat_request.py app/services/grok/services/chat_result.py app/services/cf_refresh/scheduler.py app/services/cf_refresh/solver.py tests`
Expected: `All checks passed!`

- [ ] Run: `python -m pytest tests/test_lifespan_startup_shutdown.py -q`
Expected: startup/shutdown smoke flows pass consistently.

- [ ] Run workspace diagnostics on touched Python files before final merge.
Expected: no new diagnostics introduced in changed code.

## Coverage Review

- **Storage contract normalization:** covered by Task 1.
- **Config fail-fast/degraded semantics:** covered by Task 2.
- **Token persistence + shutdown flush:** covered by Task 3.
- **Unsafe local multi-worker guard:** covered by Task 4.
- **`/health` and `/ready`:** covered by Task 5.
- **Integration tests for token manager/storage persistence:** covered by Tasks 1, 3, and final verification.
- **`cf_refresh` retry/observability:** covered by Task 9.
- **`chat.py` complexity reduction:** covered by Task 7.
- **Startup/shutdown smoke tests:** covered by Task 8.

No accepted requirement is left without an owning task.

---

Plan complete and saved to `docs/superpowers/plans/2026-04-07-runtime-stability-hardening.md`. Two execution options:

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

**Which approach?**
