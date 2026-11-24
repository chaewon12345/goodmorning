"""에이전트가 쓰는 계산 도구 (LLM 없이 코드로 계산하는 부분).

- 메뉴 카탈로그: data/stores.json 이 있으면 그걸, 없으면 아래 DEFAULT_STORES
- rank_menus / predict_wait_min: menu-ranker 브랜치의 ml/ 모듈이 있으면 그걸, 없으면 간단한 대체 로직
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KST = timezone(timedelta(hours=9))

BUDGET_KRW = 8000          # 1회 주문 한도 (가드레일)
GETTING_READY_MIN = 32     # 씻고 옷 입는 시간
WALK_HOME_MIN, RIDE_MIN, WALK_STORE_MIN = 7, 18, 4
SAFETY_MARGIN_MIN = 1

DEFAULT_STORES = [{
    "store_id": "S01", "store_name": "모닝카페 여의도역 3번 출구점", "open": "07:00", "close": "20:00",
    "menu": [
        # eat_time_min: 먹는 데 걸리는 분, walkable: 걸으면서 먹을 수 있나 (영양 값은 예시)
        {"menu_id": "M01", "menu_name": "에그 샌드위치 + 아메리카노", "price_krw": 7200, "prep_min": 4,
         "eat_time_min": 8, "walkable": False, "protein_g": 14, "sugar_g": 5, "tags": ["든든"]},
        {"menu_id": "M03", "menu_name": "그릭요거트 + 바나나", "price_krw": 6500, "prep_min": 2,
         "eat_time_min": 3, "walkable": True, "protein_g": 12, "sugar_g": 14, "tags": ["가벼움"]},
        {"menu_id": "M04", "menu_name": "에그 브리또", "price_krw": 5200, "prep_min": 3,
         "eat_time_min": 4, "walkable": True, "protein_g": 13, "sugar_g": 3, "tags": ["든든", "단백질"]},
        {"menu_id": "M05", "menu_name": "바나나 + 두유", "price_krw": 3800, "prep_min": 1,
         "eat_time_min": 2, "walkable": True, "protein_g": 7, "sugar_g": 18, "tags": ["가벼움"]},
        {"menu_id": "M07", "menu_name": "닭가슴살 샐러드볼 + 라떼", "price_krw": 9800, "prep_min": 5,
         "eat_time_min": 15, "walkable": False, "protein_g": 28, "sugar_g": 9, "tags": ["든든", "단백질"]},
    ],
}]


# --------------------------------------------------------------------------- 카탈로그
def load_stores() -> list[dict]:
    p = ROOT / "data" / "stores.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else DEFAULT_STORES


def menu_index() -> dict[str, dict]:
    return {m["menu_id"]: {**m, "store_id": s["store_id"], "store_name": s["store_name"]}
            for s in load_stores() for m in s["menu"]}


# --------------------------------------------------------------------------- 오늘 상황
def get_today_context(user_id: str, date: str, woke_at: str | None) -> dict:
    """알람(기상 시각)·캘린더로 오늘 출발 시각과 '집에서 먹을 수 있는 여유 시간'을 계산.
    TODO(calendar): data/calendar_mock.json 을 읽어 첫 일정·외근을 반영."""
    woke = _parse_time(date, woke_at or "07:10")
    depart = _parse_time(date, "08:15")
    available = int((depart - woke).total_seconds() // 60) - GETTING_READY_MIN
    return {
        "user_id": user_id, "date": date,
        "woke_at": woke.isoformat(), "depart_at": depart.isoformat(),
        "available_min": max(available, 0),
        "walk_min": WALK_HOME_MIN + WALK_STORE_MIN,
    }


def _parse_time(date: str, value: str) -> datetime:
    if "T" in value:
        t = datetime.fromisoformat(value)
        return t if t.tzinfo else t.replace(tzinfo=KST)
    return datetime.fromisoformat(f"{date}T{value}:00").replace(tzinfo=KST)


def fits_time(menu: dict, available_min: int) -> bool:
    """여유 시간 조건: 5분 미만이면 걸으며 먹는 메뉴만, 그 외에는 먹는 시간이 여유 안에 들어와야 함."""
    if available_min < 5:
        return bool(menu["walkable"])
    return menu["eat_time_min"] <= available_min


# --------------------------------------------------------------------------- 메뉴 랭킹
def rank_menus(today: dict, weather: str = "clear", history=None) -> list[str]:
    """취향 순 후보 menu_id 목록 (여유 시간 조건을 통과한 것만)."""
    try:  # menu-ranker 브랜치가 합쳐지면 이쪽이 쓰인다
        from ml.menu_ranker import rank_menus as model_rank  # type: ignore
        cands = model_rank(today, weather, history=history)
        return [c.menu_id if hasattr(c, "menu_id") else c["menu_id"] for c in cands]
    except ImportError:
        pass
    menus = menu_index()
    usual_order = ["M01", "M03", "M04", "M05", "M07"]  # 대체 로직: 평소 많이 먹은 순이라고 가정
    ok = [m for m in usual_order if m in menus and fits_time(menus[m], today["available_min"])]
    return ok or [m for m in usual_order if m in menus and menus[m]["walkable"]]


# --------------------------------------------------------------------------- 대기·픽업 계산
def predict_wait_min(store_id: str, at: datetime, menu_ids: list[str]) -> float:
    try:
        from ml.wait_model import predict_wait_min as model_wait  # type: ignore
        return float(model_wait(store_id, at, menu_ids))
    except ImportError:
        menus = menu_index()
        return max(menus[m]["prep_min"] for m in menu_ids) + 1.0  # 제조 + 대기 1분


def plan_pickup(today: dict, menu_id: str, delay_min: int = 0) -> dict:
    """OrderPlan 에 들어갈 시간 필드 계산 (승인 전, order_id 없음)."""
    m = menu_index()[menu_id]
    depart = datetime.fromisoformat(today["depart_at"])
    arrival = depart + timedelta(minutes=WALK_HOME_MIN + RIDE_MIN + delay_min + WALK_STORE_MIN)
    wait = predict_wait_min(m["store_id"], arrival, [menu_id])
    ready = arrival - timedelta(minutes=SAFETY_MARGIN_MIN)
    return {
        "order_id": None, "menu_id": menu_id, "menu_name": m["menu_name"],
        "store_id": m["store_id"], "store_name": m["store_name"], "price_krw": m["price_krw"],
        "arrival_at": arrival, "prep_start_at": ready - timedelta(minutes=wait),
        "ready_at": ready, "pickup_at": arrival,
        "wait_min": wait, "safety_margin_min": SAFETY_MARGIN_MIN, "status": "proposed",
    }


def guardrail(plan: dict, today: dict) -> str | None:
    """문제가 있으면 사용자에게 보여줄 이유, 없으면 None."""
    m = menu_index().get(plan["menu_id"])
    if m is None:
        return "메뉴 정보를 찾지 못했어요."
    if plan["price_krw"] > BUDGET_KRW:
        return f"오늘 메뉴가 평소 한도({BUDGET_KRW:,}원)보다 조금 비싸요."
    if not fits_time(m, today["available_min"]):
        return "오늘 여유 시간보다 먹는 데 오래 걸리는 메뉴예요."
    return None
