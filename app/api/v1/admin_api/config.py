import os
import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from app.core.auth import verify_app_key
from app.core.config import config
from app.core.logger import logger, LOG_DIR
from app.services.grok.services.model import ModelService
from app.services.token import get_token_manager
from app.core.storage import (
    get_storage as get_storage_backend,
    LocalStorage,
    RedisStorage,
    SQLStorage,
)
from app.services.cf_refresh.scheduler import refresh_once

router = APIRouter()


def _clear_log_dir() -> dict:
    """Xoa toan bo noi dung trong thu muc log, nhung giu lai thu muc."""
    log_dir = Path(LOG_DIR)
    log_dir.mkdir(parents=True, exist_ok=True)
    deleted_files = 0
    deleted_dirs = 0
    released_bytes = 0

    for child in log_dir.iterdir():
        try:
            if child.is_file() or child.is_symlink():
                try:
                    released_bytes += child.stat().st_size
                except OSError:
                    pass
                child.unlink(missing_ok=True)
                deleted_files += 1
                continue
            if child.is_dir():
                for nested in child.rglob("*"):
                    if nested.is_file():
                        try:
                            released_bytes += nested.stat().st_size
                        except OSError:
                            pass
                shutil.rmtree(child, ignore_errors=False)
                deleted_dirs += 1
        except FileNotFoundError:
            continue

    return {
        "log_dir": str(log_dir),
        "deleted_files": deleted_files,
        "deleted_dirs": deleted_dirs,
        "released_bytes": released_bytes,
    }


@router.get("/verify", dependencies=[Depends(verify_app_key)])
async def admin_verify():
    """Xac minh khoa truy cap quan tri (app_key)"""
    return {"status": "success"}


@router.get("/config", dependencies=[Depends(verify_app_key)])
async def get_config():
    """Lay cau hinh hien tai"""
    # Cong khai dict cau hinh goc
    return config._config


@router.post("/config", dependencies=[Depends(verify_app_key)])
async def update_config(data: dict):
    """Cap nhat cau hinh"""
    try:
        await config.update(data)
        return {"status": "success", "message": "Da cap nhat cau hinh"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/config/cf-refresh", dependencies=[Depends(verify_app_key)])
async def refresh_cf_clearance():
    """Lam moi cf_clearance thu cong."""
    try:
        success = await refresh_once()
        if not success:
            raise HTTPException(status_code=500, detail="Lam moi that bai, vui long kiem tra FlareSolverr, proxy va cau hinh mang")
        proxy_conf = (config._config or {}).get("proxy", {}) if isinstance(config._config, dict) else {}
        return {
            "status": "success",
            "message": "Da lam moi CF Clearance",
            "data": {
                "browser": proxy_conf.get("browser") or "",
                "user_agent": proxy_conf.get("user_agent") or "",
                "has_cf_clearance": bool(proxy_conf.get("cf_clearance")),
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Manual cf_clearance refresh failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/config/clear-logs", dependencies=[Depends(verify_app_key)])
async def clear_logs():
    """Xoa rong thu muc log."""
    try:
        result = _clear_log_dir()
        return {
            "status": "success",
            "message": "Thu muc log da duoc xoa rong",
            "data": result,
        }
    except Exception as e:
        logger.error(f"Clear log directory failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/model-routing/meta", dependencies=[Depends(verify_app_key)])
async def get_model_routing_meta():
    """Lay metadata model va pool can thiet cho giao dien dinh tuyen pool mo hinh."""
    token_mgr = await get_token_manager()
    pool_names = set(token_mgr.pools.keys())
    pool_names.update({"ssoBasic", "ssoSuper"})

    models = [
        {
            "id": item.model_id,
            "display_name": item.display_name,
        }
        for item in ModelService.list()
    ]

    return {
        "models": models,
        "pools": sorted(pool_names),
    }


@router.get("/storage", dependencies=[Depends(verify_app_key)])
async def admin_get_storage():
    """Lay che do luu tru hien tai"""
    storage_type = os.getenv("SERVER_STORAGE_TYPE", "").lower()
    if not storage_type:
        storage = get_storage_backend()
        if isinstance(storage, LocalStorage):
            storage_type = "local"
        elif isinstance(storage, RedisStorage):
            storage_type = "redis"
        elif isinstance(storage, SQLStorage):
            storage_type = {
                "mysql": "mysql",
                "mariadb": "mysql",
                "postgres": "pgsql",
                "postgresql": "pgsql",
                "pgsql": "pgsql",
            }.get(storage.dialect, storage.dialect)
    return {"type": storage_type or "local"}
