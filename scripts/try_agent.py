"""터미널에서 에이전트 시나리오 돌려보기 (합류 1 확인용).

  python3 scripts/try_agent.py            # 시나리오 4개 자동 실행
  python3 scripts/try_agent.py --chat     # 직접 버튼 골라가며 대화
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent import interface as a  # noqa: E402

DATE = "2026-11-25"


def show(r):
    o = r.order
    extra = f"  주문 {o.order_id or '(승인 전)'} {o.menu_name} {o.price_krw:,}원 픽업 {o.pickup_at:%H:%M}" if o else ""
    print(f"  [{r.step}] {r.message}  {r.options or ''}{extra}" + (f"\n    이유: {r.reason}" if r.reason else ""))
    return r


def scenarios():
    print("\n① 평범한 아침: 평소대로"); r = show(a.start("u1", DATE)); show(a.resume(r.thread_id, "평소대로"))
    print("\n② 늦잠(07:40 기상): 평소대로 → 걸으며 먹는 메뉴 + 지하철 지연")
    r = show(a.start("u2", DATE, "07:40")); r = show(a.resume(r.thread_id, "평소대로"))
    show(a.on_delay(r.order.order_id, "[2호선] 신호장애로 열차 운행이 약 15분 지연되고 있습니다 (7시 30분 기준)"))
    print("\n③ 오늘은 다르게 → 든든하게 → 한도 초과 확인 → 주문")
    r = show(a.start("u3", DATE)); show(a.resume(r.thread_id, "오늘은 다르게"))
    show(a.resume(r.thread_id, "든든하게")); show(a.resume(r.thread_id, "주문할게요"))
    print("\n④ 건너뛰기"); r = show(a.start("u4", DATE)); show(a.resume(r.thread_id, "건너뛸래요"))


def chat():
    woke = input("기상 시각 (엔터 = 07:10): ").strip() or None
    r = show(a.start("me", DATE, woke))
    while r.options:
        ans = input(f"  선택 {r.options} 또는 직접 입력: ").strip()
        free = None if ans in r.options else ans
        r = show(a.resume(r.thread_id, ans if ans in r.options else r.options[0], free))


if __name__ == "__main__":
    chat() if "--chat" in sys.argv else scenarios()
