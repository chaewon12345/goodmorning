"""스텁(가짜 에이전트). AGENT_MODE=stub 일 때 interface.py가 이 파일을 쓴다.

백엔드는 이 세 함수만 부른다. 나중에 진짜 LangGraph 에이전트로 바꿔도
함수 이름 · 인자 · 반환 형식(AgentReply)은 그대로라 백엔드 · 앱은 고칠 게 없다.

스텁 시나리오 (버튼 글자 = answer 값)
  start ─ ask_breakfast ["평소대로", "오늘은 다르게", "건너뛸래요"]
    평소대로      → ordered        (woke_at이 07:30 이후면 '늦잠' → 걸으면서 먹는 메뉴)
    오늘은 다르게 → ask_followup  ["가볍게", "든든하게"]
        가볍게    → ordered
        든든하게  → need_confirm  ["주문할게요", "그만둘게요"]   (금액 한도 초과 예시, order_id=null)
            주문할게요 → ordered
            그만둘게요 → skipped
    건너뛸래요    → skipped
  on_delay(order_id, "...약 15분 지연...") → replanned (픽업 시각 +지연분)

백엔드 저장 규칙: step이 ordered / replanned 인 응답의 order를 order_id 기준으로 저장(덮어쓰기)한다.
"""
from __future__ import annotations

import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # 루트의 contracts.py
from contracts import AgentReply, OrderPlan  # noqa: E402

KST = timezone(timedelta(hours=9))
BUDGET_KRW = 8000

MENUS = {
    "usual": dict(menu_id="M01", menu_name="에그 샌드위치 + 아메리카노", price_krw=7200),
    "walk": dict(menu_id="M03", menu_name="그릭요거트 + 바나나", price_krw=6500),
    "hearty": dict(menu_id="M07", menu_name="닭가슴살 샐러드볼 + 라떼", price_krw=9800),
}
STORE = dict(store_id="S01", store_name="모닝카페 여의도역 3번 출구점")

# 스텁 전용 메모리 (진짜 에이전트는 LangGraph 체크포인터가 대신함)
_threads: dict[str, dict] = {}
_orders: dict[str, OrderPlan] = {}
_order_thread: dict[str, str] = {}
_next_id = [1001]


def _at(date: str, hhmm: str) -> datetime:
    return datetime.fromisoformat(f"{date}T{hhmm}:00").replace(tzinfo=KST)


def _plan(date: str, menu_key: str, depart: str = "08:15", travel_min: int = 29,
          wait_min: float = 3, margin: float = 1) -> OrderPlan:
    arrival = _at(date, depart) + timedelta(minutes=travel_min)
    ready = arrival - timedelta(minutes=margin)
    return OrderPlan(**MENUS[menu_key], **STORE,
                     arrival_at=arrival, prep_start_at=ready - timedelta(minutes=wait_min),
                     ready_at=ready, pickup_at=arrival,
                     wait_min=wait_min, safety_margin_min=margin, status="proposed")


def _place(plan: OrderPlan) -> OrderPlan:
    oid = str(_next_id[0])
    _next_id[0] += 1
    placed = plan.model_copy(update={"order_id": oid, "status": "placed"})
    _orders[oid] = placed
    return placed


def _hm(t: datetime) -> str:
    return f"{t.hour}:{t.minute:02d}"


def _ordered(tid: str, order: OrderPlan, reason: str) -> AgentReply:
    _threads[tid]["stage"] = "done"
    _order_thread[order.order_id] = tid
    return AgentReply(thread_id=tid, step="ordered",
                      message=f"{_hm(order.pickup_at)} {order.store_name}에서 받으세요.",
                      order=order, reason=reason)


def start(user_id: str, date: str, woke_at: str | None = None) -> AgentReply:
    """기상 직후. woke_at은 "07:40" 또는 ISO 문자열(선택, 늦잠 데모용)."""
    tid = f"{user_id}:{date}"
    woke = (woke_at or "07:10")[-14:-9] if "T" in (woke_at or "") else (woke_at or "07:10")
    _threads[tid] = {"date": date, "late": woke >= "07:30", "stage": "ask_breakfast"}
    return AgentReply(thread_id=tid, step="ask_breakfast",
                      message="좋은 아침이에요! 오늘 아침 어떻게 할까요?",
                      options=["평소대로", "오늘은 다르게", "건너뛸래요"])


def resume(thread_id: str, answer: str, free_text: str | None = None) -> AgentReply:
    """사용자가 버튼을 누르거나 입력했을 때. answer = 누른 버튼 글자 그대로."""
    st = _threads.get(thread_id)
    if st is None:
        return AgentReply(thread_id=thread_id, step="error", message="아침 대화를 찾지 못했어요. 다시 시작해 주세요.",
                          options=["다시 시작"])
    date, stage = st["date"], st["stage"]

    if answer in ("건너뛸래요", "그만둘게요"):
        st["stage"] = "done"
        return AgentReply(thread_id=thread_id, step="skipped", message="알겠어요, 오늘은 가볍게 시작해요!")

    if stage == "ask_breakfast" and answer == "평소대로":
        if st["late"]:
            return _ordered(thread_id, _place(_plan(date, "walk")),
                            "여유가 3분이라 걸으면서 드시기 좋은 메뉴로 골랐어요.")
        return _ordered(thread_id, _place(_plan(date, "usual")), "평소 이 요일에 자주 드신 메뉴로 준비했어요.")

    if stage == "ask_breakfast" and answer == "오늘은 다르게":
        st["stage"] = "ask_followup"
        return AgentReply(thread_id=thread_id, step="ask_followup",
                          message="오늘은 어떤 아침이 끌리세요? 직접 적어 주셔도 돼요.",
                          options=["가볍게", "든든하게"])

    if stage == "ask_followup":
        if answer == "든든하게" or (free_text and "든든" in free_text):
            plan = _plan(date, "hearty", wait_min=5)
            st.update(stage="need_confirm", pending=plan)
            return AgentReply(thread_id=thread_id, step="need_confirm",
                              message=f"오늘 메뉴가 평소 한도({BUDGET_KRW:,}원)보다 조금 비싸요. 그래도 주문할까요?",
                              options=["주문할게요", "그만둘게요"], order=plan,
                              reason="든든한 메뉴를 원하셔서 단백질이 많은 걸로 골랐어요.")
        return _ordered(thread_id, _place(_plan(date, "walk")), "가볍게 드실 수 있는 메뉴로 골랐어요.")

    if stage == "need_confirm" and answer == "주문할게요":
        return _ordered(thread_id, _place(st["pending"]), "확인해 주셔서 바로 주문했어요.")

    return AgentReply(thread_id=thread_id, step="error", message="잠깐 문제가 생겼어요. 다시 시도해 주세요.",
                      options=["다시 시도"], reason=f"알 수 없는 답: stage={stage}, answer={answer}")


_DELAY_RE = re.compile(r"(?<![\d])(?<!시 )(\d+)\s*분")  # "7시 30분" 같은 시각은 제외


def on_delay(order_id: str, notice_text: str) -> AgentReply:
    """지하철 지연 공지가 들어왔을 때 (데모 버튼)."""
    order = _orders.get(order_id)
    if order is None:
        return AgentReply(thread_id="unknown", step="error", message="주문을 찾지 못했어요.", options=["다시 시도"])
    tid = _order_thread.get(order_id, "unknown")
    m = _DELAY_RE.search(notice_text)
    delay = int(m.group(1)) if m else 0
    if order.status != "placed" or delay == 0:
        return AgentReply(thread_id=tid, step="replanned", order=order,
                          message="이미 만들고 있어서 시간은 그대로예요. 조금 일찍 나와 있을 수 있어요.",
                          reason="제조가 시작된 뒤라 시간을 바꾸지 않았어요.")
    d = timedelta(minutes=delay)
    new = order.model_copy(update={k: getattr(order, k) + d for k in ("arrival_at", "prep_start_at", "ready_at", "pickup_at")})
    _orders[order_id] = new
    return AgentReply(thread_id=tid, step="replanned", order=new,
                      message=f"지하철이 {delay}분 정도 늦어지고 있어요. 픽업을 {_hm(new.pickup_at)}로 미뤄 뒀어요.",
                      reason="매장에도 제조 시작 시각을 바꿔 알렸어요.")


def get_order(order_id: str) -> OrderPlan | None:
    return _orders.get(order_id)
