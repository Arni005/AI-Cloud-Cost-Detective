"""FastAPI Backend - Main Application"""
from dotenv import load_dotenv
# Load environment variables
load_dotenv()  

import os
import uuid
import bcrypt
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect, Header
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from aws_scanner import AWSScanner
from ai_analyzer import AIAnalyzer
from db import db



# Configuration
JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-change-this")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24

# Store for WebSocket connections
active_connections: Dict[str, set] = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage app startup and shutdown"""
    # Startup
    print("Starting up application...")
    await db.connect()
    await db.initialize_tables()
    yield
    # Shutdown
    print("Shutting down application...")
    await db.disconnect()


app = FastAPI(title="AI Cloud Cost Detective Backend", lifespan=lifespan)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Helper Functions ====================


def create_jwt_token(user_id: int) -> str:
    """Create JWT token for user"""
    payload = {
        "user_id": user_id,
        "exp": datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def verify_jwt_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


async def get_current_user(token: Optional[str] = None) -> Optional[int]:
    """Dependency to get current user from JWT"""
    if not token:
        # Extract from Authorization header
        return None

    payload = verify_jwt_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    return user_id


# ==================== Auth Endpoints ====================


@app.post("/api/auth/signup")
async def signup(request: Dict[str, str]):
    """Register a new user"""
    email = request.get("email")
    password = request.get("password")

    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password required")

    # Hash password
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    # Create user
    user_id = await db.create_user(email, password_hash)

    if not user_id:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create JWT token
    token = create_jwt_token(user_id)

    return {"message": "User created successfully", "token": token, "user_id": user_id}


@app.post("/api/auth/login")
async def login(request: Dict[str, str]):
    """Login user"""
    email = request.get("email")
    password = request.get("password")

    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password required")

    # Get user
    user = await db.get_user_by_email(email)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Verify password
    if not bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # Create JWT token
    token = create_jwt_token(user["id"])

    return {"message": "Login successful", "token": token, "user_id": user["id"]}


# ==================== AWS Endpoints ====================


@app.get("/api/regions")
async def get_regions(authorization: Optional[str] = Header(None)):
    """Get list of available AWS regions"""
    if authorization:
        token = authorization.replace("Bearer ", "")
        user_id = await get_current_user(token)
        if not user_id:
            raise HTTPException(status_code=401, detail="Unauthorized")

    scanner = AWSScanner()
    regions = scanner.get_regions()

    if scanner.errors:
        raise HTTPException(status_code=500, detail="; ".join(scanner.errors))

    return {"regions": regions}


@app.post("/api/analyze")
async def analyze_resources(request: Dict[str, str], authorization: Optional[str] = Header(None)):
    """Analyze AWS resources in a region"""
    # Verify authentication
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")

    token = authorization.replace("Bearer ", "")
    user_id = await get_current_user(token)

    if not user_id:
        raise HTTPException(status_code=401, detail="Unauthorized")

    region = request.get("region")
    if not region:
        raise HTTPException(status_code=400, detail="Region required")

    # Generate analysis ID
    analysis_id = str(uuid.uuid4())

    try:
        # Scan AWS resources
        scanner = AWSScanner()
        resources = scanner.scan_region(region)
        print("Resources returned:", {k: type(v).__name__ for k, v in resources.items()})  # ← add this
        if scanner.errors:
            print(f"Scan errors: {scanner.errors}")

        # Analyze with AI
        analyzer = AIAnalyzer()
        analysis = analyzer.analyze_resources(resources)

        # Count resources and issues
        resources_scanned = sum(len(r) for r in resources.values())
        issues_found = len(analysis.get("issues", []))
        estimated_savings = analysis.get("total_estimated_monthly_savings", "Unknown")

        # Store in database
        db_analysis_id = await db.create_analysis(
            user_id=user_id,
            region=region,
            resources_scanned=resources_scanned,
            issues_found=issues_found,
            estimated_savings=estimated_savings,
            analysis_result=analysis,
        )

        return {
            "analysis_id": db_analysis_id,
            "region": region,
            "resources_scanned": resources_scanned,
            "issues_found": issues_found,
            "estimated_savings": estimated_savings,
            "summary": analysis.get("summary"),
            "issues": analysis.get("issues", []),
        }

    except Exception as e:
        print(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/history")
async def get_history(authorization: Optional[str] = Header(None)):
    """Get analysis history for authenticated user"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")

    token = authorization.replace("Bearer ", "")
    user_id = await get_current_user(token)

    if not user_id:
        raise HTTPException(status_code=401, detail="Unauthorized")

    histories = await db.get_analyses_for_user(user_id)
    return {"histories": histories}


@app.get("/api/analysis/{analysis_id}")
async def get_analysis_detail(
    analysis_id: int, authorization: Optional[str] = Header(None)
):
    """Get detailed analysis report"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing authorization header")

    token = authorization.replace("Bearer ", "")
    user_id = await get_current_user(token)

    if not user_id:
        raise HTTPException(status_code=401, detail="Unauthorized")

    analysis = await db.get_analysis(analysis_id, user_id)

    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    return analysis


# ==================== WebSocket Endpoint ====================


@app.websocket("/ws/progress/{analysis_id}")
async def websocket_endpoint(websocket: WebSocket, analysis_id: str):
    """WebSocket endpoint for live progress updates"""
    await websocket.accept()

    if analysis_id not in active_connections:
        active_connections[analysis_id] = set()

    active_connections[analysis_id].add(websocket)

    try:
        while True:
            data = await websocket.receive_text()
            # Echo back or handle incoming messages
            if data:
                pass
    except WebSocketDisconnect:
        active_connections[analysis_id].discard(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.close()


# ==================== Health Check ====================


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
