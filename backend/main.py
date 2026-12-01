
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from backend.agent import ask_agent
from backend.database import (
    initialize_database,
    create_ticket_request,
    list_ticket_requests,
)

app = FastAPI(
    title="TechNova AI Operations Assistant",
    description="RAG + tool-calling assistant for a synthetic IT operations environment.",
    version="1.0.0",
)


@app.on_event("startup")
def startup():
    initialize_database()


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class TicketRequest(BaseModel):
    incident_id: str = Field(min_length=4, max_length=30)
    requested_by: str = Field(min_length=2, max_length=100)
    short_description: str = Field(min_length=5, max_length=500)


@app.get("/")
def home():
    return {
        "message": "TechNova AI Operations API is running."
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/ask")
def ask(request: AskRequest):
    try:
        answer = ask_agent(request.question)
        return {
            "question": request.question,
            "answer": answer,
        }
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to process your question. Please try again.",
        )


@app.post("/tickets/request")
def request_ticket(request: TicketRequest):
    try:
        result = create_ticket_request(
            request.incident_id,
            request.requested_by,
            request.short_description,
        )

        return {
            "message": "Ticket request saved. Human approval is required.",
            **result,
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to save ticket request.",
        )


@app.get("/tickets/requests")
def get_ticket_requests():
    try:
        return {"requests": list_ticket_requests()}
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve ticket requests.",
        )
