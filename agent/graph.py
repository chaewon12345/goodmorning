"""모닝모닝 LangGraph 에이전트.

흐름
  today → ask(interrupt) ─┬ 평소대로 ───────────────→ recommend → plan → guard ─┬ 통과 → place → END
                          ├ 오늘은 다르게 → followup(interrupt) ↗                └ 문제 → confirm(interrupt) ─┬ 주문할게요 → place
                          └ 건너뛸래요 → skip → END                                                         └ 그만둘게요 → skip
interrupt 지점에서 그래프가 멈추고, 사용자의 답이 오면 SQLite 체크포인터에 저장된 상태에서 이어간다.
"""
from __future__ import annotations

import os
from langgraph.checkpoint.postgres import PostgresSaver
from functools import lru_cache

from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
import psycopg
from psycopg.rows import dict_row
from contracts import OrderPlan
from agent import llm, store, tools

class MorningState(TypedDict, total=False):
    user_id: str
    date: str
    woke_at: str | None
    today: dict
    answer: str
    free_text: str | None
    menu_id: str
    reason: str
    order: dict          # OrderPlan JSON
    issue: str | None    # 가드레일이 찾은 문제
    reply: dict          # 마지막 AgentReply (step/message/options/order/reason)


# --------------------------------------------------------------------------- 노드
def today_node(s: MorningState) -> dict:
    return {"today": tools.get_today_context(s["user_id"], s["date"], s.get("woke_at")),
            "free_text": None, "issue": None}


def ask_node(s: MorningState) -> dict:
    ans = interrupt({"step": "ask_breakfast", "message": "좋은 아침이에요! 오늘 아침 어떻게 할까요?",
                     "options": ["평소대로", "오늘은 다르게", "건너뛸래요"]})
    return {"answer": ans["answer"]}


def followup_node(s: MorningState) -> dict:
    ans = interrupt({"step": "ask_followup", "message": "오늘은 어떤 아침이 끌리세요? 직접 적어 주셔도 돼요.",
                     "options": ["가볍게", "든든하게"]})
    return {"answer": ans["answer"], "free_text": ans.get("free_text") or ans["answer"]}


def recommend_node(s: MorningState) -> dict:
    today = s["today"]
    ids = tools.rank_menus(today)
    menus = tools.menu_index()
    if s.get("free_text"):                                   # '오늘은 다르게' → LLM이 후보 중 선택
        cands = [{k: menus[i][k] for k in ("menu_id", "menu_name", "tags", "eat_time_min", "walkable",
                                           "protein_g", "sugar_g")} for i in ids[:5]]
        pick = llm.pick_menu(s["free_text"], cands)
        return {"menu_id": pick.menu_id, "reason": pick.reason}
    if today["available_min"] < 5:
        reason = f"여유가 {today['available_min']}분이라 걸으면서 드시기 좋은 메뉴로 골랐어요."
    else:
        reason = "평소 자주 드신 메뉴로 준비했어요."
    return {"menu_id": ids[0], "reason": reason}


def plan_node(s: MorningState) -> dict:
    plan = OrderPlan(**tools.plan_pickup(s["today"], s["menu_id"]))
    return {"order": plan.model_dump(mode="json"), "issue": tools.guardrail(plan.model_dump(), s["today"])}


def confirm_node(s: MorningState) -> dict:
    ans = interrupt({"step": "need_confirm", "message": f"{s['issue']} 그래도 주문할까요?",
                     "options": ["주문할게요", "그만둘게요"], "order": s["order"], "reason": s["reason"]})
    return {"answer": ans["answer"]}


def place_node(s: MorningState, config) -> dict:
    tid = config["configurable"]["thread_id"]
    order = OrderPlan.model_validate({**s["order"], "order_id": store.next_order_id(), "status": "placed"})
    store.save_order(order, tid)
    t = order.pickup_at
    return {"order": order.model_dump(mode="json"),
            "reply": {"step": "ordered", "message": f"{t.hour}:{t.minute:02d} {order.store_name}에서 받으세요.",
                      "options": [], "order": order.model_dump(mode="json"), "reason": llm.clean(s["reason"])}}


def skip_node(s: MorningState) -> dict:
    return {"reply": {"step": "skipped", "message": "알겠어요, 오늘은 가볍게 시작해요!", "options": []}}


# --------------------------------------------------------------------------- 분기
def after_ask(s: MorningState) -> str:
    return {"평소대로": "recommend", "오늘은 다르게": "followup"}.get(s["answer"], "skip")


def after_guard(s: MorningState) -> str:
    return "confirm" if s.get("issue") else "place"


def after_confirm(s: MorningState) -> str:
    return "place" if s["answer"] == "주문할게요" else "skip"


# --------------------------------------------------------------------------- 그래프
def build(checkpointer) -> Any:
    g = StateGraph(MorningState)
    for name, fn in [("today", today_node), ("ask", ask_node), ("followup", followup_node),
                     ("recommend", recommend_node), ("plan", plan_node), ("confirm", confirm_node),
                     ("place", place_node), ("skip", skip_node)]:
        g.add_node(name, fn)
    g.add_edge(START, "today")
    g.add_edge("today", "ask")
    g.add_conditional_edges("ask", after_ask, ["recommend", "followup", "skip"])
    g.add_edge("followup", "recommend")
    g.add_edge("recommend", "plan")
    g.add_conditional_edges("plan", after_guard, ["confirm", "place"])
    g.add_conditional_edges("confirm", after_confirm, ["place", "skip"])
    g.add_edge("place", END)
    g.add_edge("skip", END)
    return g.compile(checkpointer=checkpointer)


@lru_cache
def get_graph():
    db_uri = os.getenv("DATABASE_URL")

    if not db_uri:
        raise RuntimeError("DATABASE_URL 환경 변수가 설정되지 않았습니다.")

    conn = psycopg.connect(
        db_uri,
        autocommit=True,
        row_factory=dict_row,
    )

    saver = PostgresSaver(conn)
    saver.setup()

    return build(saver), saver
