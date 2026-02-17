# /apps/shared/schemas.py

import pydantic

class HealthCheck(pydantic.BaseModel):
    """
    A simple schema to confirm the API is responsive.
    This proves that both the Manager and Worker can import from the shared directory.
    """
    status: str = "ok"
    service: str = "shared"
    version: str = "0.0.1" 

    redis_status: str = "unknown" # for extended health check
    mongo_status: str = "unknown" # for extended health check

class GuestAuthResponse(pydantic.BaseModel):
    """
    Response schema for guest user authentication.
    """
    status: str = "registered"
    user_id: str
    role: str = "guest"
    # Additional info like session_token would go here if we were sending it directly