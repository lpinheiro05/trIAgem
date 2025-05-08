from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from triage_agent import TriageAgent
import json

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your Rails app's domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active sessions
sessions = {}


class TriageRequest(BaseModel):
    session_id: str
    response: str = None


class TriageResponse(BaseModel):
    type: str
    content: str
    protocol_info: list = None
    risk_level: str = None
    summary: str = None
    session_id: str = None


@app.post("/triage/start")
async def start_triage():
    """Start a new triage session"""
    agent = TriageAgent()
    session_id = str(len(sessions) + 1)
    sessions[session_id] = agent

    first_question = agent.get_next_question()
    return {
        "type": first_question["type"],
        "content": first_question["content"],
        "session_id": session_id,
    }


@app.post("/triage/continue")
async def continue_triage(request: TriageRequest):
    """Continue an existing triage session"""
    if request.session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    agent = sessions[request.session_id]
    response = agent.process_response(request.response)

    if response["type"] == "analysis":
        # Clean up the session
        del sessions[request.session_id]

        return TriageResponse(
            type=response["type"],
            content="Analysis complete",
            protocol_info=response["protocol_info"],
            risk_level=response["risk_level"],
            summary=response["summary"],
        )
    else:
        return TriageResponse(
            type=response["type"],
            content=response["content"],
            session_id=request.session_id,
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
