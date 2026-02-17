# /apps/manager/main.py

import os
import sys
import logging
import asyncio
from datetime import datetime
from fastapi import FastAPI, Request, Response, status, Header
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from uuid import uuid4
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.types import ASGIApp

# CORE dependencies
from core.config import settings
from services.database import db_service
from services.redis_service import redis_service

# This import tests our shared volume mount and defines new response models
from shared.schemas import HealthCheck, GuestAuthResponse

# Ensure .env is loaded (Pydantic-Settings typically handles this, but explicit is fine)
load_dotenv()

# --- Setup Logging ---
logging.basicConfig(level=settings.LOG_LEVEL, stream=sys.stdout)
logger = logging.getLogger("Manager")

# --- Custom Security Middleware (Gatekeeper) ---
class GatekeeperMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint):
        path = request.url.path

        # 1. WHITE-LIST ROUTES (Always Open, no auth needed)
        if path in ["/", "/docs", "/openapi.json"] or \
           path.startswith("/api/health") or \
           path.startswith("/api/init-db") or \
           request.method == "OPTIONS": 
            return await call_next(request)

        # 2. DEV MODE BYPASS (Write Operations for testing with curl without secrets for non-admin paths)
        if settings.MODE == "DEV":
            if not path.startswith("/api/admin"):
                 return await call_next(request)

        # 3. PUBLIC READ ACCESS (SEO / Guest Friendly - No secret needed for GET operations to non-admin paths)
        if request.method == "GET" and not path.startswith("/api/admin"):
            return await call_next(request)

        # 4. STRICT PROD/ADMIN AUTHENTICATION (For POST, PUT, DELETE, and all /api/admin/* routes)
        client_key = request.headers.get("X-Shadow-Secret")
        
        if client_key != settings.ADMIN_SECRET: 
            logger.warning(f"⛔ Access Denied: Invalid X-Shadow-Secret for {request.client.host} {request.method} {path}")
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN, 
                content={"detail": "🛡️ Access Denied: Invalid X-Shadow-Secret"}
            )

        return await call_next(request)


# --- APP INITIALIZATION ---
app = FastAPI(
    title="Shadow Systems Manager", 
    version="2.0.0",
    docs_url="/docs" if settings.MODE == "DEV" else None,      # Disable docs in PROD for security
    redoc_url=None                                           # Disable redoc everywhere
)

# --- Register Gatekeeper (Security Layer First) ---
app.add_middleware(GatekeeperMiddleware)

# --- Register CORS (Browser Access Layer) ---
if settings.MODE == "DEV":
    allow_origins = ["*"]
else:
    allow_origins = [f"https://{settings.DOMAIN_NAME}", f"http://{settings.DOMAIN_NAME}"] 
    
app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"], 
)

# --- ROUTES ---
# Existing endpoints. No need to include_router if they're in the same file for now.

@app.get("/api/health", response_model=HealthCheck)
async def health_check_route(): 
    mongo_status = "disconnected"
    if db_service.is_connected(): # Using the new helper method
        mongo_status = "connected"

    redis_status = "disconnected"
    if redis_service.client is not None: 
        try:
            redis_ping_successful = await redis_service.client.ping()
            if redis_ping_successful:
                redis_status = "connected"
            # Else, redis_status remains disconnected due to previous initialization
        except Exception as e:
            logger.warning(f"⚠️ Redis ping failed during health check: {e}")
            redis_status = "disconnected"
    
    return HealthCheck(
        service="manager",
        redis_status=redis_status,
        mongo_status=mongo_status
    )

@app.post("/api/init-db", status_code=status.HTTP_200_OK)
async def init_db_route(x_shadow_secret: str = Header(None)):
    if settings.MODE == "PROD" and x_shadow_secret != settings.ADMIN_SECRET:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"detail": "Unauthorized: Invalid X-Shadow-Secret"}
        )
    
    logger.info("Received request to initialize database indexes.")
    if not db_service.is_connected(): # Check for connection
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": "Database service is not available. Please try again later."}
        )
    await db_service.create_indexes()
    return {"message": "Database indexes initialized successfully."}


@app.post("/api/auth/guest", response_model=GuestAuthResponse, status_code=status.HTTP_200_OK)
async def register_guest_user(response: Response, x_shadow_secret: str = Header(None)):
    if settings.MODE == "PROD" and x_shadow_secret != settings.ADMIN_SECRET:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"detail": "Unauthorized: Invalid X-Shadow-Secret"}
        )

    # Ensure DB is connected before attempting operations
    if not db_service.is_connected():
        logger.error("Attempted guest registration with disconnected MongoDB.")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": "Database service is not available. Cannot register guest user."}
        )

    guest_user_id = f"guest_{uuid4().hex[:12]}"
    logger.info(f"Registering new guest user: {guest_user_id}")

    if settings.MODE == "DEV":
        response.set_cookie(
            key="shadow_session",
            value=f"dev_guest_session_{guest_user_id}",
            httponly=True,
            max_age=3600 * 24 * 30, # 30 days
            samesite="lax",
            secure=False if settings.MODE == "DEV" else True,
            path="/"
        )

    await db_service.db.users.insert_one({
        "_id": guest_user_id,
        "type": "guest",
        "role": "free",
        "created_at": datetime.utcnow()
    })
    
    return GuestAuthResponse(user_id=guest_user_id, role="guest")


# --- Root Endpoint for Browser Diagnostics ---
@app.get("/")
async def root():
    return {"message": "Shadow Manager API Level 2026 active. Go to /docs for API details."}

# --- LIFECYCLE EVENTS (Remaining, uncomment and integrate bot_manager later) ---
@app.on_event("startup")
async def startup_event_app_wide():
    logger.info(f"Initializing Shadow Brain in {settings.MODE} mode...")
    
    await db_service.connect()
    await redis_service.connect()
    # Ensure indexes are created AFTER connection (as part of connect lifecycle or separately)
    # create_indexes should be safe to call multiple times, but relies on db_service being ready
    if db_service.is_connected():
        await db_service.create_indexes()
    else:
        logger.error("❌ MongoDB not connected at startup, skipping index creation.")


@app.on_event("shutdown")
async def shutdown_event_app_wide():
    await db_service.disconnect()
    await redis_service.disconnect()
    logger.info("Shadow Brain deactivated.")