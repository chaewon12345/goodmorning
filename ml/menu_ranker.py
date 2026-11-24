"""메뉴 랭킹: 취향 점수 + 여유 시간 필터 + 주간 영양 균형.

rank_menus(today, weather="clear", history=None) -> list[dict]
  today   : dict 또는 객체 (user_id, date, available_min 필요) — 에이전트는 dict, 평가 스크립트는 객체로 넘김
  history : 주문 이력 DataFrame (평가 때는 학습 구간만 넘겨 누수 방지). None이면 data/orders.csv
  반환    : [{"menu_id", "score", "why"}] 점수 높은 순. 여유 시간 조건을 통과한 메뉴만.

점수 (설명 가능한 규칙 기반 — 모델 이름으로 과장하지 않기)
  취향    = 이 사용자의 전체 비율 + 같은 요일 비율 ×0.7 + 최근 2주 비율 ×0.3
  날씨    = 비 오는 날 '따뜻' 태그 +0.25
  영양    = 최근 7일 단백질 평균이 15g 미만이면 단백질 많은 메뉴 가점,
            당 평균이 10g 초과면 당 많은 메뉴 감점
"""
from __future__ import annotations

import json
from datetime import date as Date, timedelta
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"
PROTEIN_TARGET_G, SUGAR_LIMIT_G = 15, 10


def _get(obj, key, default=None):
    return obj.get(key, default) if isinstance(obj, dict) else getattr(obj, key, default)


@lru_cache
def _stores() -> list[dict]:
    p = DATA / "stores.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    from agent.tools import DEFAULT_STORES  # 데이터 생성 전이면 에이전트 기본 메뉴
    return DEFAULT_STORES


@lru_cache
def _routines() -> dict:
    p = DATA / "routine.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


@lru_cache
def _orders() -> pd.DataFrame:
    p = DATA / "orders.csv"
    return pd.read_csv(p, parse_dates=["date"]) if p.exists() else pd.DataFrame(
        columns=["date", "user_id", "weekday", "weather", "available_min", "menu_id", "store_id"])


def fits_time(m: dict, available: int) -> bool:
    """먹는 시간이 여유 안에 들어오고, 여유 5분 미만이면 걸으며 먹을 수 있어야 함"""
    return m["eat_time_min"] <= available and (available >= 5 or m["walkable"])


def _menus_for(user_id: str) -> list[dict]:
    store_id = _routines().get(user_id, {}).get("store_id")
    stores = [s for s in _stores() if s["store_id"] == store_id] or _stores()[:1]
    return [m for s in stores for m in s["menu"]]


def rank_menus(today, weather: str = "clear", history: pd.DataFrame | None = None) -> list[dict]:
    user_id = _get(today, "user_id")
    day = pd.Timestamp(_get(today, "date"))
    available = int(_get(today, "available_min", 30))
    hist = _orders() if history is None else history.copy()
    if not hist.empty:
        hist["date"] = pd.to_datetime(hist["date"])
        hist = hist[(hist.user_id == user_id) & (hist.date < day)]

    menus = _menus_for(user_id)
    ok = [m for m in menus if fits_time(m, available)]
    if not ok:  # 아무것도 안 맞으면(여유 0~1분) 빨리 먹는 걸으며 가능 메뉴 순 — 가드레일이 사용자에게 확인
        ok = sorted([m for m in menus if m["walkable"]] or menus, key=lambda m: m["eat_time_min"])

    n = max(len(hist), 1)
    all_cnt = hist.menu_id.value_counts() if not hist.empty else pd.Series(dtype=int)
    same_wd = hist[hist.weekday == day.weekday()].menu_id.value_counts() if not hist.empty else all_cnt
    recent = hist[hist.date >= day - timedelta(days=14)].menu_id.value_counts() if not hist.empty else all_cnt
    last7 = hist[hist.date >= day - timedelta(days=7)]
    info = {m["menu_id"]: m for m in menus}
    eaten = [info[x] for x in last7.menu_id if x in info]
    avg_protein = sum(m["protein_g"] for m in eaten) / len(eaten) if eaten else PROTEIN_TARGET_G
    avg_sugar = sum(m["sugar_g"] for m in eaten) / len(eaten) if eaten else 0

    out = []
    for m in ok:
        k, why = m["menu_id"], []
        taste = (all_cnt.get(k, 0) / n
                 + 0.7 * same_wd.get(k, 0) / max(same_wd.sum(), 1)
                 + 0.3 * recent.get(k, 0) / max(recent.sum(), 1))
        score = taste
        if all_cnt.get(k, 0) >= 3:
            why.append("자주 드신 메뉴")
        if same_wd.get(k, 0) >= 2:
            why.append("이 요일에 자주 드심")
        if weather == "rain" and "따뜻" in m["tags"]:
            score += 0.25
            why.append("비 오는 날 따뜻한 메뉴")
        if avg_protein < PROTEIN_TARGET_G and m["protein_g"] >= 15:
            score += 0.15
            why.append("이번 주 단백질 보충")
        if avg_sugar > SUGAR_LIMIT_G and m["sugar_g"] > SUGAR_LIMIT_G:
            score -= 0.15
        if available < 5:
            why.append(f"여유 {available}분에 걸으며 가능")
        out.append({"menu_id": k, "score": round(score, 4), "why": why})
    return sorted(out, key=lambda c: -c["score"])
