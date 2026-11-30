import os
from datetime import date
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent.interface import get_order, on_delay, resume, start
from contracts import OrderPlan


def get_allowed_origins() -> list[str]:
    value = os.getenv("FRONTEND_ORIGINS", "")
    return [origin.strip() for origin in value.split(",") if origin.strip()]


app = FastAPI(title="goodmorning agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "Authorization"],
)


class StartRequest(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    date: date
    woke_at: str | None = Field(default=None, pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")


class ResumeRequest(BaseModel):
    thread_id: str = Field(min_length=1)
    answer: str = Field(min_length=1)
    free_text: str | None = None


class DelayRequest(BaseModel):
    order_id: str
    notice_text: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/start")
def start_agent(request: StartRequest) -> dict[str, Any]:
    reply = start(request.user_id, request.date.isoformat(), request.woke_at)
    return reply.model_dump(mode="json")


@app.post("/api/resume")
def resume_agent(request: ResumeRequest) -> dict[str, Any]:
    reply = resume(request.thread_id, request.answer, request.free_text)
    return reply.model_dump(mode="json")


@app.post("/api/on-delay")
def handle_delay(request: DelayRequest) -> dict[str, Any]:
    reply = on_delay(request.order_id, request.notice_text)
    return reply.model_dump(mode="json")


@app.get("/api/orders/{order_id}", response_model=OrderPlan)
def get_order_details(order_id: str) -> OrderPlan:
    order = get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="주문을 찾을 수 없어요.")
    return order
