from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
from contextlib import asynccontextmanager
import time
import os

from api.routes import webhooks, documents
from database.connection import engine, Base
from utils.logger import setup_logger
from config.settings import settings

logger = setup_logger(__name__)

# Rate limiting storage (in-memory for simplicity, use Redis for production scale)
rate_limit_storage = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info("🚀 API Server starting up...")
    logger.info(f"📊 Environment: {settings.APP_ENV}")
    
    # Create database tables
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database tables initialized")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
    
    yield
    
    # Shutdown
    logger.info("👋 API Server shutting down...")


app = FastAPI(
    title="Pi One Meeting Intelligence API",
    description="Production-ready API for transcript analysis and meeting intelligence",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan
)


# CORS Configuration - Production Ready
def get_allowed_origins():
    """Get CORS origins based on environment"""
    base_origins = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ]
    
    # Add production frontend URL if configured
    frontend_url = getattr(settings, 'FRONTEND_URL', None)
    if frontend_url and frontend_url not in base_origins:
        base_origins.append(frontend_url)
    
    # Add any extra origins from environment
    extra_origins = os.getenv('CORS_ORIGINS', '').split(',')
    base_origins.extend([o.strip() for o in extra_origins if o.strip()])
    
    return base_origins


app.add_middleware(
    CORSMiddleware,
    # allow_origins=get_allowed_origins(), 
    allow_origins=["*"], # Allow all for local dev to prevent port issues
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID", "X-Rate-Limit-Remaining"],
)


# Request Logging Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests with timing"""
    start_time = time.time()
    request_id = f"{int(time.time() * 1000)}-{os.urandom(4).hex()}"
    
    # Process request
    try:
        response = await call_next(request)
    except Exception as e:
        logger.error(f"[{request_id}] ❌ Request failed: {e}")
        raise
    
    # Calculate duration
    duration = time.time() - start_time
    
    # Log request
    log_line = f"[{request_id}] {request.method} {request.url.path} - {response.status_code} ({duration:.3f}s)"
    if response.status_code >= 400:
        logger.warning(log_line)
    else:
        logger.info(log_line)
    
    # Add headers
    response.headers["X-Request-ID"] = request_id
    response.headers["X-Response-Time"] = f"{duration:.3f}s"
    
    return response


# Simple Rate Limiting Middleware
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    """Simple rate limiting: 100 requests per minute per IP"""
    # Skip rate limiting for health checks
    if request.url.path in ["/health", "/api/v1/health", "/api/docs", "/api/redoc"]:
        return await call_next(request)
    
    client_ip = request.client.host if request.client else "unknown"
    current_minute = int(time.time() / 60)
    rate_key = f"{client_ip}:{current_minute}"
    
    # Get/increment request count
    request_count = rate_limit_storage.get(rate_key, 0) + 1
    rate_limit_storage[rate_key] = request_count
    
    # Clean old entries (simple cleanup)
    old_keys = [k for k in rate_limit_storage if not k.endswith(f":{current_minute}")]
    for k in old_keys[:100]:  # Clean max 100 at a time to avoid blocking
        rate_limit_storage.pop(k, None)
    
    # Check rate limit
    rate_limit = 100  # requests per minute
    if request_count > rate_limit:
        logger.warning(f"Rate limit exceeded for {client_ip}")
        return JSONResponse(
            status_code=429,
            content={"detail": "Too many requests. Please slow down."},
            headers={"Retry-After": "60", "X-Rate-Limit-Remaining": "0"}
        )
    
    response = await call_next(request)
    response.headers["X-Rate-Limit-Remaining"] = str(rate_limit - request_count)
    return response


# Include Routers
app.include_router(
    documents.router, 
    prefix="/api/v1/documents", 
    tags=["Documents"]
)
app.include_router(
    webhooks.router, 
    prefix="/api/v1/webhooks", 
    tags=["Webhooks"]
)


# Health Check Endpoints
@app.get("/health", tags=["Health"])
async def health_check():
    """Basic health check"""
    return {"status": "healthy", "version": "2.0.0"}


@app.get("/api/v1/health", tags=["Health"])
async def api_health_check():
    """Detailed API health check"""
    health_status = {
        "status": "healthy",
        "version": "2.0.0",
        "environment": settings.APP_ENV,
        "services": {}
    }
    
    # Check database
    try:
        from database.connection import SessionLocal
        from sqlalchemy import text
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        health_status["services"]["database"] = "connected"
    except Exception as e:
        health_status["services"]["database"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check Redis/Celery
    try:
        from celery_app import celery_app
        celery_app.control.ping(timeout=1)
        health_status["services"]["celery"] = "connected"
    except Exception:
        health_status["services"]["celery"] = "unavailable"
    
    # Check Ollama/LLM
    try:
        import ollama
        ollama.list()
        health_status["services"]["llm"] = "available"
    except Exception:
        health_status["services"]["llm"] = "unavailable"
    
    return health_status


# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle uncaught exceptions gracefully"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal error occurred. Please try again later.",
            "error_type": type(exc).__name__
        }
    )


# API Info Endpoint
@app.get("/api/v1/info", tags=["Info"])
async def api_info():
    """Get API information"""
    return {
        "name": "Pi One Meeting Intelligence API",
        "version": "2.0.0",
        "description": "Production-ready API for transcript analysis and meeting intelligence",
        "endpoints": {
            "meetings": "/api/v1/meetings",
            "webhooks": "/api/v1/webhooks",
            "transcript_webhooks": "/api/v1/transcript-webhooks",
            "health": "/health",
            "docs": "/api/docs"
        }
    }
