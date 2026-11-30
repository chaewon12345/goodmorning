"""에이전트 진입 함수 3개 — 백엔드는 이 함수들만 부른다.

AGENT_MODE=stub 이면 가짜 에이전트(interface_stub.py), 그 외에는 LangGraph 에이전트.
함수 이름 · 인자 · 반환 형식(AgentReply)은 contracts.py 약속 그대로.
"""
from __future__ import annotations

import os
import sys
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # 루트의 contracts.py
from contracts import AgentReply, OrderPlan  # noqa: E402

try:  # .env 의 OPENAI_API_KEY, AGENT_MODE 등을 환경변수로 불러오기
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass


if os.getenv("AGENT_MODE", "graph").lower() == "stub":
    from agent.interface_stub import get_order, on_delay, resume, start  # noqa: F401,E402
else:
    from langgraph.types import Command  # noqa: E402

    from agent import llm, store  # noqa: E402
    from agent.graph import get_graph  # noqa: E402

    def _cfg(thread_id: str) -> dict:
        return {"configurable": {"thread_id": thread_id}}

    def _to_reply(thread_id: str, result: dict) -> AgentReply:
        if result.get("__interrupt__"):
            return AgentReply(thread_id=thread_id, **result["__interrupt__"][0].value)
        return AgentReply(thread_id=thread_id, **result["reply"])

    def _error(thread_id: str, e: Exception | str) -> AgentReply:
        return AgentReply(thread_id=thread_id, step="error", message="잠깐 문제가 생겼어요. 다시 시도해 주세요.",
                          options=["다시 시도"], reason=str(e)[:200])

    def start(user_id: str, date: str, woke_at: str | None = None) -> AgentReply:
        tid = f"{user_id}:{date}"
        graph, saver = get_graph()
        try:
            saver.delete_thread(tid)  # 같은 날 다시 시작하면 처음부터 (데모 반복용)
            return _to_reply(tid, graph.invoke({"user_id": user_id, "date": date, "woke_at": woke_at}, _cfg(tid)))
        except Exception as e:
            return _error(tid, e)

    def get_order(order_id: str) -> OrderPlan | None:
        found = store.get_order(order_id)
        return found[0] if found else None

    def resume(thread_id: str, answer: str, free_text: str | None = None) -> AgentReply:
        graph, _ = get_graph()
        if not graph.get_state(_cfg(thread_id)).next:  # 멈춰 있는 대화가 없음
            return AgentReply(thread_id=thread_id, step="error", message="아침 대화를 찾지 못했어요. 다시 시작해 주세요.",
                              options=["다시 시작"])
        try:
            result = graph.invoke(Command(resume={"answer": answer, "free_text": free_text}), _cfg(thread_id))
            return _to_reply(thread_id, result)
        except Exception as e:
            return _error(thread_id, e)

    def on_delay(order_id: str, notice_text: str) -> AgentReply:
        found = store.get_order(order_id)
        if found is None:
            return AgentReply(thread_id="unknown", step="error", message="주문을 찾지 못했어요.", options=["다시 시도"])
        order, tid = found
        from agent.tools import get_routine
        user_line = get_routine(tid.split(":")[0])["line"]
        info = llm.parse_delay(notice_text, user_line)
        if not info.affects_user or info.delay_min <= 0:
            return AgentReply(thread_id=tid, step="replanned", order=order,
                              message="타시는 노선에는 영향이 없어서 시간은 그대로예요.")
        if order.status != "placed":
            return AgentReply(thread_id=tid, step="replanned", order=order,
                              message="이미 만들고 있어서 시간은 그대로예요. 조금 일찍 나와 있을 수 있어요.",
                              reason="제조가 시작된 뒤라 시간을 바꾸지 않았어요.")
        d = timedelta(minutes=info.delay_min)
        new = order.model_copy(update={k: getattr(order, k) + d
                                       for k in ("arrival_at", "prep_start_at", "ready_at", "pickup_at")})
        store.save_order(new, tid)
        t = new.pickup_at
        return AgentReply(thread_id=tid, step="replanned", order=new,
                          message=f"{info.line}이 {info.delay_min}분 정도 늦어지고 있어요. 픽업을 {t.hour}:{t.minute:02d}로 미뤄 뒀어요.",
                          reason="매장에도 제조 시작 시각을 바꿔 알렸어요.")
