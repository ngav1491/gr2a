"""
Diem vao ung dung Grok2API

Khoi tao ung dung FastAPI va dang ky cac tuyen duong
"""

from contextlib import asynccontextmanager
import argparse
import os
import platform
import sys
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
APP_DIR = BASE_DIR / "app"

# Dam bao thu muc goc cua du an nam trong sys.path (giup khi Vercel dat CWD khac)
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

env_file = BASE_DIR / ".env"
if env_file.exists():
    load_dotenv(env_file)

from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi import Depends  # noqa: E402

from app.core.auth import verify_api_key  # noqa: E402
from app.core.config import get_config  # noqa: E402
from app.core.logger import logger, setup_logging  # noqa: E402
from app.core.exceptions import register_exception_handlers  # noqa: E402
from app.core.response_middleware import ResponseLoggerMiddleware  # noqa: E402
from app.api.v1.chat import router as chat_router  # noqa: E402
from app.api.v1.image import router as image_router  # noqa: E402
from app.api.v1.nsfw import router as nsfw_router  # noqa: E402
from app.api.v1.files import router as files_router  # noqa: E402
from app.api.v1.models import router as models_router  # noqa: E402
from app.api.v1.response import router as responses_router  # noqa: E402
from app.services.token import get_scheduler  # noqa: E402
from app.api.v1.admin_api import router as admin_router
from app.api.v1.public_api import router as public_router
from app.api.v1.video_api import router as video_router
from app.api.pages import router as pages_router
from fastapi.staticfiles import StaticFiles

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Quan ly vong doi ung dung"""
    # Trong giai doan khoi dong som, chi khoi tao log console; sau khi tai cau hinh moi quyet dinh co ghi file hay khong.
    setup_logging(
        level=os.getenv("LOG_LEVEL", "INFO"), json_console=False, file_logging=False
    )

    # 1. Dang ky cau hinh mac dinh cua dich vu
    from app.core.config import config, register_defaults
    from app.services.grok.defaults import get_grok_defaults

    register_defaults(get_grok_defaults())

    # 2. Tai cau hinh
    await config.load()
    setup_logging(
        level=os.getenv("LOG_LEVEL", "INFO"),
        json_console=False,
        file_logging=get_config("app.app_log_enabled", True),
    )

    # 3. Hien thi thong tin khoi dong dich vu
    logger.info("Starting Grok2API...")
    logger.info(f"Platform: {platform.system()} {platform.release()}")
    logger.info(f"Python: {sys.version.split()[0]}")

    # 4. Khoi dong bo lap lich lam moi Token
    refresh_enabled = get_config("token.auto_refresh", True)
    if refresh_enabled:
        basic_interval = get_config("token.refresh_interval_hours", 8)
        super_interval = get_config("token.super_refresh_interval_hours", 2)
        interval = min(basic_interval, super_interval)
        scheduler = get_scheduler(interval)
        scheduler.start()

    # 5. Khoi dong lam moi cf_clearance tu dong
    #    Bien moi truong FLARESOLVERR_URL se duoc ghi vao cau hinh lam gia tri ban dau (tuong thich voi cach trien khai cu)
    _flaresolverr_env = os.getenv("FLARESOLVERR_URL", "")
    if _flaresolverr_env and not get_config("proxy.flaresolverr_url"):
        await config.update({
            "proxy": {
                "enabled": True,
                "flaresolverr_url": _flaresolverr_env,
                "refresh_interval": int(os.getenv("CF_REFRESH_INTERVAL", "600")),
                "timeout": int(os.getenv("CF_TIMEOUT", "60")),
            }
        })

    from app.services.cf_refresh import start as cf_refresh_start
    cf_refresh_start()

    logger.info("Application startup complete.")
    yield

    # Tat
    logger.info("Shutting down Grok2API...")

    from app.services.cf_refresh import stop as cf_refresh_stop
    cf_refresh_stop()

    from app.core.storage import StorageFactory

    if StorageFactory._instance:
        await StorageFactory._instance.close()

    if refresh_enabled:
        scheduler = get_scheduler()
        scheduler.stop()


def create_app() -> FastAPI:
    """Tao ung dung FastAPI"""
    app = FastAPI(
        title="Grok2API",
        lifespan=lifespan,
    )

    # Cau hinh CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Middleware log request va ID
    app.add_middleware(ResponseLoggerMiddleware)

    # Dang ky bo xu ly ngoai le
    register_exception_handlers(app)

    # Dang ky router
    app.include_router(
        chat_router, prefix="/v1", dependencies=[Depends(verify_api_key)]
    )
    app.include_router(
        image_router, prefix="/v1", dependencies=[Depends(verify_api_key)]
    )
    app.include_router(
        nsfw_router, prefix="/v1", dependencies=[Depends(verify_api_key)]
    )
    app.include_router(
        models_router, prefix="/v1", dependencies=[Depends(verify_api_key)]
    )
    app.include_router(
        responses_router, prefix="/v1", dependencies=[Depends(verify_api_key)]
    )
    # Tuong thich voi mot so client goi truc tiep /responses (khong kem /v1)
    app.include_router(
        responses_router, dependencies=[Depends(verify_api_key)]
    )
    app.include_router(
        video_router, prefix="/v1", dependencies=[Depends(verify_api_key)]
    )
    app.include_router(files_router, prefix="/v1/files")

    # Phuc vu tep tinh
    static_dir = APP_DIR / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=static_dir), name="static")

    # Dang ky router quan tri va cong khai
    app.include_router(admin_router, prefix="/v1/admin")
    app.include_router(public_router, prefix="/v1/public")
    app.include_router(pages_router)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    parser = argparse.ArgumentParser(description="Khoi dong dich vu Grok2API")
    parser.add_argument(
        "--host",
        default=os.getenv("SERVER_HOST", "0.0.0.0"),
        help="Dia chi lang nghe, mac dinh doc tu SERVER_HOST hoac 0.0.0.0",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=int(os.getenv("SERVER_PORT", "8000")),
        help="Cong lang nghe, mac dinh doc tu SERVER_PORT hoac 8000",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=int(os.getenv("SERVER_WORKERS", "1")),
        help="So luong worker, mac dinh doc tu SERVER_WORKERS hoac 1",
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Bat tai lai nong (che do phat trien)",
    )

    args = parser.parse_args()

    host = args.host
    port = args.port
    workers = args.workers
    reload_enabled = args.reload

    # Kiem tra nen tang
    is_windows = platform.system() == "Windows"

    # Tu dong ha cap
    if is_windows and workers > 1:
        logger.warning(
            f"Windows platform detected. Multiple workers ({workers}) is not supported. "
            "Using single worker instead."
        )
        workers = 1

    # uvicorn khong ho tro bat dong thoi reload va nhieu worker
    if reload_enabled and workers > 1:
        logger.warning(
            f"Reload mode detected. Multiple workers ({workers}) is not supported. "
            "Using single worker instead."
        )
        workers = 1

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        workers=workers,
        reload=reload_enabled,
        log_level=os.getenv("LOG_LEVEL", "INFO").lower(),
    )
