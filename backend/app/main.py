from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
from typing import Callable, Awaitable
from starlette.responses import Response
import logging
import time
from app.config import settings
from app.core import init_db
from app.api import auth, chat
from app.utils import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler"""
    # Startup
    logger.info("Starting application...")
    init_db()
    logger.info("Database initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    

# Create FastAPI app với cấu hình phù hợp môi trường
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Vietnamese RAG Chatbot API with LangGraph and Gemini",
    lifespan=lifespan,
    # Tắt docs trong production, bật trong development
    docs_url="/docs" if settings.DEBUG or settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.DEBUG or settings.ENVIRONMENT == "development" else None,
    openapi_url="/openapi.json" if settings.DEBUG or settings.ENVIRONMENT == "development" else None,
    # Debug mode
    debug=settings.DEBUG
)


# CORS middleware - Permissive cho development
if settings.ENVIRONMENT == "development":
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Cho phép tất cả origins trong development
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
else:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next: Callable[[Request], Awaitable[Response]]):
    """Add processing time to response headers"""
    start_time = time.time()
    
    # Log request trong development mode
    if settings.DEBUG or settings.ENVIRONMENT == "development":
        logger.info(f"Request: {request.method} {request.url.path}")
    
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    
    # Log response time trong development mode
    if settings.DEBUG or settings.ENVIRONMENT == "development":
        logger.info(f"Response: {request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s")
    
    return response


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    logger.error(f"Validation error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={
            "detail": "Dữ liệu không hợp lệ",
            "errors": exc.errors()
        }
    )
    
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general errors"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    # Trong môi trường development, trả về thông tin lỗi chi tiết
    if settings.DEBUG or settings.ENVIRONMENT == "development":
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": "Đã xảy ra lỗi máy chủ nội bộ",
                "error": str(exc),
                "type": type(exc).__name__,
                "traceback": str(exc.__traceback__) if hasattr(exc, '__traceback__') else None
            }
        )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Đã xảy ra lỗi máy chủ nội bộ"
        }
    )
    

# Include router
@app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
@app.include_router(chat.router, prefix="/api/v1/chat", tags=["Chat"])


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Vietnamese RAG Chatbot API",
        "version": settings.APP_VERSION,
        "status": "running"
    }
    
    
# Health check endpoint
@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }
    

if __name__== "__main__":
    import uvicorn
    
    # Cấu hình development-friendly
    reload = settings.DEBUG or settings.ENVIRONMENT == "development"
    log_level = "debug" if reload else "info"
    
    logger.info(f"Starting server on {settings.HOST}:{settings.PORT}")
    logger.info(f"Hot reload: {reload}")
    logger.info(f"Log level: {log_level}")
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=reload,
        log_level=log_level,
        access_log=reload  # Enable access log trong development
    )