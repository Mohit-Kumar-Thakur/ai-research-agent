from groq import Groq
from ddgs import DDGS
from dotenv import load_dotenv
import os
import json

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ---- DEFINE TOOLS ----
# These are the actions the agent can take

def search_web(query: str) -> str:
    """Search the web and return results"""
    print(f"  🔍 Searching web for: '{query}'")
    with DDGS() as ddgs:
        results = list(ddgs.text(query, max_results=3))
    
    if not results:
        return "No results found"
    
    formatted = []
    for r in results:
        formatted.append(f"Title: {r['title']}\nSummary: {r['body']}\nURL: {r['href']}")
    
    return "\n\n".join(formatted)

def summarise_text(text: str) -> str:
    """Summarise a long text into key points"""
    print(f"  📝 Summarising text...")
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "Summarise the following text into 3-5 clear bullet points."
            },
            {
                "role": "user",
                "content": text
            }
        ],
        temperature=0.3
    )
    return response.choices[0].message.content

def calculate(expression: str) -> str:
    """Safely evaluate a math expression"""
    print(f"  🧮 Calculating: {expression}")
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except:
        return "Could not calculate that expression"

# Tool registry — maps tool names to functions
TOOLS = {
    "search_web": search_web,
    "summarise_text": summarise_text,
    "calculate": calculate
}

# Tool descriptions sent to the LLM
TOOL_DESCRIPTIONS = """
You have access to these tools:

1. search_web(query) — searches the internet for current information
   Use when: you need facts, recent information, or external knowledge

2. summarise_text(text) — summarises long text into bullet points.
   Use when: you have gathered enough information and need to condense it

3. calculate(expression) — evaluates math expressions like "2 + 2" or "100 * 0.15"
   Use when: you need to compute something numerical

To use a tool, respond in this exact JSON format:
{
    "thought": "your reasoning about what to do next",
    "action": "tool_name",
    "input": "input to the tool"
}

When you have enough information to answer, respond in this format:
{
    "thought": "I have enough information to answer",
    "action": "final_answer",
    "input": "your complete answer here"
}

Always respond with valid JSON only. No extra text.
"""

# ---- THE AGENT LOOP ----
def run_agent(user_goal: str, max_steps: int = 8):
    print(f"\n{'='*60}")
    print(f"🤖 Agent Goal: {user_goal}")
    print(f"{'='*60}\n")
    
    # Conversation history for the agent
    messages = [
        {
            "role": "system",
            "content": f"""You are a research agent. Your job is to 
            complete the user's research goal step by step using tools.
            
            {TOOL_DESCRIPTIONS}
            
            Think carefully before each step. Use tools when needed.
            Always respond with valid JSON only."""
        },
        {
            "role": "user",
            "content": user_goal
        }
    ]
    
    # The agentic loop
    for step in range(max_steps):
        print(f"--- Step {step + 1} ---")
        
        # Ask LLM what to do next
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            temperature=0.3
        )
        
        raw = response.choices[0].message.content
        
        # Parse the JSON response
        try:
            action_data = json.loads(raw)
        except json.JSONDecodeError:
            # Try to extract JSON if there's extra text
            import re
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            if match:
                action_data = json.loads(match.group())
            else:
                print("Agent returned invalid JSON, stopping.")
                break
        
        thought = action_data.get("thought", "")
        action = action_data.get("action", "")
        action_input = action_data.get("input", "")
        
        print(f"💭 Thought: {thought}")
        print(f"⚡ Action: {action}")
        
        # Check if agent is done
        if action == "final_answer":
            print(f"\n{'='*60}")
            print(f"✅ Final Answer:")
            print(f"{action_input}")
            print(f"{'='*60}\n")
            return action_input
        
        # Execute the tool
        if action in TOOLS:
            tool_result = TOOLS[action](action_input)
            print(f"  Result preview: {str(tool_result)[:100]}...\n")
            
            # Add this step to conversation history
            messages.append({"role": "assistant", "content": raw})
            messages.append({
                "role": "user",
                "content": f"Tool result:\n{tool_result}\n\nContinue working toward the goal."
            })
        else:
            print(f"Unknown tool: {action}")
            break
    
    print("Max steps reached")

# ---- TEST THE AGENT ----
# run_agent("Research the topic of quantum computing and give me a summary of what it is and its main applications")
run_agent("What is the current state of AI in 2025 and how many parameters does GPT-4 have? Also calculate 1000000 * 0.0001")