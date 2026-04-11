from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import json

from database import get_db, User, ResearchHistory, create_tables
from auth import (
    hash_password, verify_password,
    create_access_token, get_current_user
)
from tasks import research_agent_task
import redis

# Create tables on startup
app = FastAPI(title="AI Research Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create tables on startup
create_tables()

redis_client = redis.Redis(host='localhost', port=6379, db=0)

# ---- SCHEMAS ----
class UserSignup(BaseModel):
    username: str
    email: str
    password: str

class ResearchRequest(BaseModel):
    query: str

class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str

# ---- AUTH ENDPOINTS ----

@app.post("/signup")
def signup(user_data: UserSignup, db: Session = Depends(get_db)):
    # Check if username exists
    existing_user = db.query(User).filter(
        User.username == user_data.username
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username already taken"
        )
    
    # Check if email exists
    existing_email = db.query(User).filter(
        User.email == user_data.email
    ).first()
    if existing_email:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    # Create new user
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hash_password(user_data.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Return token immediately after signup
    token = create_access_token({"sub": new_user.username})
    return {
        "access_token": token,
        "token_type": "bearer",
        "username": new_user.username
    }

@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    # Find user
    user = db.query(User).filter(
        User.username == form_data.username
    ).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password"
        )
    
    token = create_access_token({"sub": user.username})
    return {
        "access_token": token,
        "token_type": "bearer",
        "username": user.username
    }

@app.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "username": current_user.username,
        "email": current_user.email
    }

# ---- RESEARCH ENDPOINTS ----

@app.post("/research", response_model=TaskResponse)
def start_research(
    request: ResearchRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    task = research_agent_task.delay(request.query)
    
    # Save to history immediately with pending status
    history = ResearchHistory(
        user_id=current_user.id,
        query=request.query,
        result="pending",
        sources="[]"
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    
    return TaskResponse(
        task_id=task.id,
        status="queued",
        message=f"Research started for: {request.query}"
    )

@app.get("/result/{task_id}")
def get_result(
    task_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    task = research_agent_task.AsyncResult(task_id)
    
    if task.state == "PENDING":
        return {"task_id": task_id, "status": "pending"}
    elif task.state == "SUCCESS":
        result_data = task.result
        
        # Update history with result
        history = db.query(ResearchHistory).filter(
            ResearchHistory.user_id == current_user.id,
            ResearchHistory.query == result_data.get("query", "")
        ).order_by(ResearchHistory.created_at.desc()).first()
        
        if history:
            history.result = result_data.get("result", "")
            history.sources = json.dumps(result_data.get("sources", []))
            db.commit()
        
        return {
            "task_id": task_id,
            "status": "completed",
            "result": result_data
        }
    elif task.state == "FAILURE":
        return {"task_id": task_id, "status": "failed"}
    else:
        return {"task_id": task_id, "status": "running"}

@app.get("/history")
def get_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    history = db.query(ResearchHistory).filter(
        ResearchHistory.user_id == current_user.id,
        ResearchHistory.result != "pending"
    ).order_by(ResearchHistory.created_at.desc()).limit(20).all()
    
    return [
        {
            "id": h.id,
            "query": h.query,
            "result": h.result,
            "sources": json.loads(h.sources) if h.sources else [],
            "created_at": h.created_at.isoformat()
        }
        for h in history
    ]

@app.get("/health")
def health_check():
    try:
        redis_client.ping()
        return {"status": "healthy", "redis": "connected"}
    except:
        return {"status": "unhealthy", "redis": "disconnected"}