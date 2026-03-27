import time
import logging
from fastapi import Request

logger = logging.getLogger("banking_lms")
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


async def logging_middleware(request: Request, call_next):
    start_time = time.perf_counter()
    logger.info(f"→ {request.method} {request.url.path}")
    response = await call_next(request)
    duration = (time.perf_counter() - start_time) * 1000
    logger.info(
        f"← {request.method} {request.url.path} | {response.status_code} | {duration:.1f}ms"
    )
    return response
