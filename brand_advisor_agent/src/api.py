from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from brand_advisor_agent.src.core.exceptions import AppException
from brand_advisor_agent.src.routes.health import router as health_router
from brand_advisor_agent.src.routes.history import router as history_router
from brand_advisor_agent.src.routes.stream import router as stream_router
from brand_advisor_agent.src.routes.threads import router as threads_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    yield


app = FastAPI(title="Brand Advisor Agent", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=int(exc.code),
        content={"error_code": exc.code.name, "detail": exc.detail},
    )


app.include_router(health_router)
app.include_router(stream_router)
app.include_router(history_router)
app.include_router(threads_router)
