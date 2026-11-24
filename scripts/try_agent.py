"""터미널에서 에이전트 시나리오 돌려보기 (합류 1 확인용).

  python3 scripts/try_agent.py            # 시나리오 4개 자동 실행
  python3 scripts/try_agent.py --chat     # 직접 버튼 골라가며 대화
"""
import re
import sys
import unicodedata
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
    print("\n② 늦잠(07:40 기상): 평소대로 → 걸으며 먹는 메뉴 + 지하철 지연 (u1은 5호선)")
    r = show(a.start("u1", "2026-11-26", "07:40")); r = show(a.resume(r.thread_id, "평소대로"))
    show(a.on_delay(r.order.order_id, "[5호선] 차량 고장으로 열차가 약 15분 지연 운행 중입니다 (7시 50분 기준)"))
    print("\n②-b 다른 노선 지연 공지 → 시간 그대로")
    show(a.on_delay(r.order.order_id, "[2호선] 신호장애로 열차 운행이 약 10분 지연되고 있습니다."))
    print("\n③ 오늘은 다르게 → 든든하게 → 한도 초과 확인 → 주문")
    r = show(a.start("u1", DATE)); show(a.resume(r.thread_id, "오늘은 다르게"))
    r2 = show(a.resume(r.thread_id, "든든하게"))
    if r2.step == "need_confirm":
        show(a.resume(r.thread_id, "주문할게요"))
    print("\n④ 건너뛰기"); r = show(a.start("u2", DATE)); show(a.resume(r.thread_id, "건너뛸래요"))


def _norm(t: str) -> str:
    """맥 터미널 한글(자모 분리)·공백 차이를 없애서 버튼 글자와 비교"""
    return re.sub(r"\s+", "", unicodedata.normalize("NFC", t))


def chat():
    woke = input("기상 시각 HH:MM (엔터 = 07:10): ").strip()
    if not re.fullmatch(r"\d{1,2}:\d{2}", woke):
        if woke:
            print("  시각 형식이 아니라 07:10으로 할게요.")
        woke = None
    r = show(a.start("u1", DATE, woke))
    while r.options:
        ans = unicodedata.normalize("NFC", input(f"  선택 {r.options} 또는 직접 입력: ").strip())
        hit = next((o for o in r.options if _norm(o) == _norm(ans)), None)
        if hit:
            r = show(a.resume(r.thread_id, hit))
        elif r.step == "ask_followup":          # 추가 질문에서는 자유 입력을 그대로 전달
            r = show(a.resume(r.thread_id, ans, ans))
        else:
            print(f"  버튼 중에서 골라 주세요: {r.options}")


if __name__ == "__main__":
    chat() if "--chat" in sys.argv else scenarios()
