"""goodmorning 공통 데이터 규칙 (프론트 · 백엔드 · 에이전트 공용)

규칙
- 시간은 전부 날짜 + 시간대가 들어간 ISO 8601: "2026-11-25T08:47:00+09:00"
  (시간대 없는 값은 검증에서 거절된다)
- 주문 승인 전(status="proposed")에는 order_id = null,
  승인된 뒤(placed 이후)에는 order_id가 반드시 있다.
- 에이전트 진입 함수는 agent/interface.py 의 세 개로 고정:
    start(user_id, date, woke_at=None) -> AgentReply
    resume(thread_id, answer, free_text=None) -> AgentReply
    on_delay(order_id, notice_text) -> AgentReply

`python contracts.py` 를 실행하면 contracts/ 폴더에 JSON 스키마와 예시 JSON이 생긴다
(안드로이드 앱 쪽에서 데이터 클래스를 맞출 때 사용).
"""
from __future__ import annotations

from typing import Literal

from pydantic import AwareDatetime, BaseModel, Field, model_validator

Step = Literal[
    "ask_breakfast",   # 아침 여부 질문
    "ask_followup",    # '오늘은 다르게' 추가 질문
    "need_confirm",    # 주문 전 확인 필요 (예: 금액 한도 초과) — order는 제안 상태
    "ordered",         # 주문 완료
    "replanned",       # 지연 등으로 픽업 시각 변경
    "skipped",         # 오늘은 건너뜀
    "error",           # 오류
]

# 주문 상태. order_id 규칙: proposed 일 때만 null.
OrderStatus = Literal[
    "proposed",    # 에이전트가 제안, 아직 승인 전 (order_id = null)
    "placed",      # 주문 접수
    "preparing",   # 매장 제조 중 (이후에는 재계획으로 시간을 바꾸지 않음)
    "ready",       # 완성, 픽업 대기
    "picked_up",   # 수령 완료
    "cancelled",   # 취소
]


class OrderPlan(BaseModel):
    """주문 한 건. 화면에 보여줄 정보 + 픽업 시각 계산 결과."""

    order_id: str | None = Field(None, description="승인 전 null")
    menu_id: str
    menu_name: str
    store_id: str
    store_name: str
    price_krw: int = Field(ge=0)

    arrival_at: AwareDatetime = Field(description="사용자가 매장에 도착할 예정 시각")
    prep_start_at: AwareDatetime = Field(description="매장이 제조를 시작할 시각")
    ready_at: AwareDatetime = Field(description="음식 완성 예정 시각")
    pickup_at: AwareDatetime = Field(description="사용자에게 안내하는 픽업 시각")

    wait_min: float = Field(ge=0, description="예측 대기 + 제조 시간(분)")
    safety_margin_min: float = Field(ge=0, description="여유 시간(분), 기본 1")
    status: OrderStatus = "proposed"

    @model_validator(mode="after")
    def _check(self) -> "OrderPlan":
        if self.status == "proposed" and self.order_id is not None:
            raise ValueError("승인 전(status=proposed)에는 order_id가 null이어야 해요")
        if self.status != "proposed" and not self.order_id:
            raise ValueError(f"status={self.status} 이면 order_id가 있어야 해요")
        if self.prep_start_at > self.ready_at:
            raise ValueError("prep_start_at은 ready_at보다 늦을 수 없어요")
        return self


class AgentReply(BaseModel):
    """에이전트가 돌려주는 답. 프론트는 step 값만 보고 화면을 정한다."""

    thread_id: str = Field(description='"{user_id}:{date}" 예: "user001:2026-11-25"')
    step: Step
    message: str = Field(description="화면에 그대로 띄울 문장 (해요체)")
    options: list[str] = Field(default_factory=list, description="버튼 글자. 누른 글자를 그대로 answer로 보낸다")
    order: OrderPlan | None = None
    reason: str | None = Field(None, description="추천·변경 이유 한 줄")

    @model_validator(mode="after")
    def _check(self) -> "AgentReply":
        if self.step in ("ordered", "replanned"):
            if self.order is None or self.order.order_id is None:
                raise ValueError(f"step={self.step} 이면 승인된 order(order_id 있음)가 필요해요")
        if self.step == "need_confirm":
            if self.order is None or self.order.status != "proposed":
                raise ValueError("step=need_confirm 이면 승인 전 order(status=proposed)가 필요해요")
        if self.step in ("ask_breakfast", "ask_followup", "need_confirm") and not self.options:
            raise ValueError(f"step={self.step} 이면 options(버튼)가 있어야 해요")
        return self


# ---------------------------------------------------------------------------
# JSON 스키마 / 예시 내보내기 (안드로이드 · 백엔드 문서용)
# ---------------------------------------------------------------------------
def _examples() -> dict[str, dict]:
    from datetime import datetime, timedelta, timezone

    kst = timezone(timedelta(hours=9))
    t = lambda hh, mm: datetime(2026, 11, 25, hh, mm, tzinfo=kst)
    base = dict(menu_id="M03", menu_name="그릭요거트 + 바나나", store_id="S01",
                store_name="모닝카페 여의도역 3번 출구점", price_krw=6500,
                arrival_at=t(8, 47), prep_start_at=t(8, 43), ready_at=t(8, 46), pickup_at=t(8, 47),
                wait_min=3, safety_margin_min=1)
    proposed = OrderPlan(**base)
    placed = OrderPlan(**base, order_id="1001", status="placed")
    return {
        "ask_breakfast": AgentReply(thread_id="user001:2026-11-25", step="ask_breakfast",
                                    message="좋은 아침이에요! 오늘 아침 어떻게 할까요?",
                                    options=["평소대로", "오늘은 다르게", "건너뛸래요"]).model_dump(mode="json"),
        "need_confirm": AgentReply(thread_id="user001:2026-11-25", step="need_confirm",
                                   message="오늘 메뉴가 평소 한도보다 조금 비싸요. 그래도 주문할까요?",
                                   options=["주문할게요", "그만둘게요"], order=proposed,
                                   reason="든든한 메뉴를 원하셔서 골랐어요.").model_dump(mode="json"),
        "ordered": AgentReply(thread_id="user001:2026-11-25", step="ordered",
                              message="8:47 모닝카페 여의도역 3번 출구점에서 받으세요.",
                              order=placed, reason="여유가 3분이라 걸으면서 드시기 좋은 메뉴로 골랐어요.").model_dump(mode="json"),
    }


if __name__ == "__main__":
    import json
    from pathlib import Path

    out = Path(__file__).with_name("contracts")
    out.mkdir(exist_ok=True)
    (out / "agent_reply.schema.json").write_text(
        json.dumps(AgentReply.model_json_schema(), ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "examples.json").write_text(json.dumps(_examples(), ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"생성: {out}/agent_reply.schema.json, {out}/examples.json")
