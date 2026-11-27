"""FastAPI adapter between the Figma React UI and agent/interface.py.

The real agent stays in agent/. Stub mode is selected only via AGENT_MODE=stub.
"""
from __future__ import annotations

import logging
import os
from datetime import date
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from agent.interface import on_delay, resume, start
from contracts import AgentReply, OrderPlan
from .orders import get_order, save_order, update_order

log = logging.getLogger(__name__)
app = FastAPI(title="모닝모닝 에이전트 연결 API", version="1.0")
origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "http://localhost:8443,http://127.0.0.1:8443,http://localhost:5173,http://127.0.0.1:5173").split(",") if x.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["GET", "POST"], allow_headers=["*"])


class MorningStart(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    date: date
    woke_at: str | None = Field(default=None, pattern=r"^(?:[01]\d|2[0-3]):[0-5]\d$")


class MorningResume(BaseModel):
    thread_id: str = Field(min_length=1)
    answer: str = Field(min_length=1)
    free_text: str | None = None


class DemoDelay(BaseModel):
    order_id: str = Field(min_length=1)
    notice_text: str = Field(default="[5호선] 차량 고장으로 열차가 약 15분 지연 운행 중입니다", min_length=1)


def _mirror(reply: AgentReply) -> AgentReply:
    if reply.step in ("ordered", "replanned") and reply.order and reply.order.order_id:
        update_order(reply.order, reply.thread_id)
    return reply


@app.get("/health")
def health() -> dict:
    return {"ok": True, "mode": os.getenv("AGENT_MODE", "graph")}


@app.post("/morning/start", response_model=AgentReply)
def morning_start(request: MorningStart) -> AgentReply:
    try:
        return _mirror(start(request.user_id, request.date.isoformat(), request.woke_at))
    except Exception:
        log.exception("Error starting morning")
        return AgentReply(thread_id=f"{request.user_id}:{request.date}", step="error", message="아침 분석 중 오류가 발생했어요.")


@app.post("/morning/resume", response_model=AgentReply)
def morning_resume(request: MorningResume) -> AgentReply:
    try:
        return _mirror(resume(request.thread_id, request.answer, request.free_text))
    except Exception:
        log.exception("Error resuming morning")
        return AgentReply(thread_id=request.thread_id, step="error", message="응답 처리에 실패했어요.")


@app.get("/orders/{order_id}", response_model=OrderPlan)
def order_lookup(order_id: str) -> OrderPlan:
    order = get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="주문을 찾을 수 없어요.")
    return order


@app.post("/demo/delay", response_model=AgentReply)
def demo_delay(request: DemoDelay) -> AgentReply:
    try:
        return _mirror(on_delay(request.order_id, request.notice_text))
    except Exception:
        log.exception("Error replanning order")
        return AgentReply(thread_id="unknown", step="error", message="지연 상황 재계산 중 오류가 발생했어요.")
