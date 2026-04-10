from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from tasks import search_web_task, research_agent_task
import redis

app = FastAPI(title="AI Research Agent API")

# Allow React frontend to talk to FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

redis_client = redis.Redis(host='localhost', port=6379, db=0)

class ResearchRequest(BaseModel):
    query: str

class TaskResponse(BaseModel):
    task_id: str
    status: str
    message: str

@app.get("/")
def root():
    return {"message": "AI Research Agent API is running"}

@app.post("/research", response_model=TaskResponse)
def start_research(request: ResearchRequest):
    task = research_agent_task.delay(request.query)
    return TaskResponse(
        task_id=task.id,
        status="queued",
        message=f"Research started for: {request.query}"
    )

@app.get("/result/{task_id}")
def get_result(task_id: str):
    task = research_agent_task.AsyncResult(task_id)
    
    if task.state == "PENDING":
        return {"task_id": task_id, "status": "pending", "message": "Task is waiting in queue"}
    elif task.state == "STARTED":
        return {"task_id": task_id, "status": "running", "message": "Agent is researching..."}
    elif task.state == "SUCCESS":
        return {"task_id": task_id, "status": "completed", "result": task.result}
    elif task.state == "FAILURE":
        return {"task_id": task_id, "status": "failed", "message": str(task.info)}

@app.get("/health")
def health_check():
    try:
        redis_client.ping()
        return {"status": "healthy", "redis": "connected"}
    except:
        return {"status": "unhealthy", "redis": "disconnected"}