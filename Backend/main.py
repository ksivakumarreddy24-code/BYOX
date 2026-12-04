
from fastapi import FastAPI, HTTPException, Header
import psycopg

from database import (
    check_database,
    register_device,
    create_session,
    create_challenge,
    verify_device_challenge
)

from schemas import (
    DeviceRegistration,
    SessionCreate,
    ChallengeVerification
)


app = FastAPI(
    title="AdaptiveTrust API",
    description="Continuous Session Security Platform",
    version="1.0.0"
)


def get_bearer_token(authorization):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Session token required")

    return authorization[7:]


@app.get("/")
def home():
    return {"message": "Welcome to AdaptiveTrust"}


@app.get("/health")
def health():
    return {"status": "healthy", "application": "AdaptiveTrust"}


@app.get("/db-health")
def database_health():
    if check_database():
        return {"status": "connected", "database": "adaptivetrust"}

    raise HTTPException(503, "Database connection failed")


@app.post("/devices/register", status_code=201)
def device_registration(device: DeviceRegistration):
    try:
        result = register_device(
            device.organisation_id,
            device.user_id,
            device.device_name,
            device.device_type,
            device.public_key
        )

        if result is None:
            raise HTTPException(404, "Active user not found")

        device_id, status, registered_at = result

        return {
            "message": "Device registration submitted",
            "device_id": str(device_id),
            "status": status,
            "registered_at": registered_at
        }

    except HTTPException:
        raise
    except psycopg.Error:
        raise HTTPException(500, "Device registration failed")


@app.post("/sessions", status_code=201)
def start_session(data: SessionCreate):
    try:
        result = create_session(
            data.organisation_id,
            data.user_id,
            data.device_id
        )

        if result is None:
            raise HTTPException(
                403,
                "User or device is inactive or not registered"
            )

        return {
            "message": "Session created",
            **result
        }

    except HTTPException:
        raise
    except psycopg.Error:
        raise HTTPException(500, "Session creation failed")


@app.post("/sessions/{session_id}/challenge")
def generate_challenge(
    session_id: str,
    authorization: str | None = Header(default=None)
):
    token = get_bearer_token(authorization)

    try:
        result = create_challenge(session_id, token)

        if result is None:
            raise HTTPException(401, "Invalid or expired session")

        return {
            "message": "Challenge generated",
            **result
        }

    except HTTPException:
        raise
    except psycopg.Error:
        raise HTTPException(500, "Challenge generation failed")


@app.post("/sessions/{session_id}/verify")
def verify_challenge(
    session_id: str,
    data: ChallengeVerification,
    authorization: str | None = Header(default=None)
):
    token = get_bearer_token(authorization)

    try:
        verified = verify_device_challenge(
            session_id,
            token,
            data.nonce,
            data.signature
        )

        if not verified:
            raise HTTPException(
                401,
                "Invalid, expired, or already-used challenge"
            )

        return {
            "message": "Device challenge verified",
            "verified": True
        }

    except HTTPException:
        raise
    except psycopg.Error:
        raise HTTPException(500, "Challenge verification failed")
