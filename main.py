from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from agent import ProjectManagerAgent

app = FastAPI(title="AI Group Project Manager")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = ProjectManagerAgent()

class ChatMessage(BaseModel):
    user: str
    message: str

class TaskInput(BaseModel):
    assigned_to: str
    task: str
    deadline: str

class DecisionInput(BaseModel):
    decision: str
    made_by: str

@app.get("/", response_class=HTMLResponse)
async def root():
    with open("templates/index.html") as f:
        return f.read()

@app.post("/chat")
async def chat(payload: ChatMessage):
    response = await agent.chat(user=payload.user, message=payload.message)
    return {"response": response}

@app.post("/assign-task")
async def assign_task(payload: TaskInput):
    result = await agent.assign_task(
        assigned_to=payload.assigned_to,
        task=payload.task,
        deadline=payload.deadline
    )
    return {"result": result}

@app.post("/log-decision")
async def log_decision(payload: DecisionInput):
    result = await agent.log_decision(
        decision=payload.decision,
        made_by=payload.made_by
    )
    return {"result": result}

@app.get("/project-status")
async def project_status():
    status = await agent.get_project_status()
    return {"status": status}

@app.get("/team-summary")
async def team_summary():
    summary = await agent.get_team_summary()
    return {"summary": summary}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
