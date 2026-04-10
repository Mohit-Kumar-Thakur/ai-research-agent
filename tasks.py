from celery import Celery
from groq import Groq
from ddgs import DDGS
from dotenv import load_dotenv
import os

load_dotenv()

# Connect Celery to Redis
celery_app = Celery(
    "research_tasks",
    broker="redis://localhost:6379/0",      # Redis as message queue
    backend="redis://localhost:6379/0"      # Redis stores results too
)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ---- CELERY TASKS ----
# The @celery_app.task decorator makes this run in background

@celery_app.task
def search_web_task(query: str) -> str:
    """Background task to search the web"""
    print(f"Worker: searching for '{query}'")
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=3))
    
    if not results:
        return "No results found"
    
    formatted = []
    for r in results:
        formatted.append(f"Title: {r['title']}\nSummary: {r['body']}")
    
    return "\n\n".join(formatted)

@celery_app.task
def research_agent_task(user_query: str) -> dict:
    """Full research agent running as background task"""
    print(f"Worker: starting research for '{user_query}'")
    
    # Step 1 - search web
    with DDGS() as ddgs:
        results = list(ddgs.text(user_query, max_results=3))
    
    if not results:
        return {"status": "error", "result": "No results found"}
    
    context = "\n".join([f"- {r['title']}: {r['body']}" for r in results])
    
    # Step 2 - summarise with LLM
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a research assistant. Summarise the search results into a clear, structured response."
            },
            {
                "role": "user",
                "content": f"Search results:\n{context}\n\nQuery: {user_query}"
            }
        ],
        temperature=0.3
    )
    
    summary = response.choices[0].message.content
    
    return {
        "status": "completed",
        "query": user_query,
        "result": summary,
        "sources": [r['href'] for r in results if 'href' in r]
    }