"""goodmorning 가짜 데이터 생성기 (seed 고정 → 누가 돌려도 같은 데이터).

  python data/generate.py            # data/ 아래 6개 파일 생성

생성 파일
  stores.json          매장 3곳 + 메뉴 (가격, 제조·먹는 시간, 걸으며 가능, 영양 — 영양 값은 예시)
  routine.json         사용자 3명의 기본 출근 루틴 (정시 직장인 / 유연근무 / 대학생)
  calendar_mock.json   데모 기간(11/25~12/4) 날짜별 알람·첫 일정 (늦잠·외근·공강 포함)
  orders.csv           10주 주문 이력 (취향 패턴을 일부러 넣음)
  wait_log.csv         매장 대기 기록 60일 (대기시간 예측 모델 학습용)
  delay_notices.jsonl  지하철 지연 공지 20개 + 정답 (지연 해석 평가용)
  subway_mock.json     데모 버튼용 지연 시나리오 3개

메뉴 ID·이름은 agent/tools.py, 앱 화면과 맞춘다. 바꾸면 하경 언니와 같이 확인.
"""
from __future__ import annotations

import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

OUT = Path(__file__).resolve().parent
SEED = 42
DEMO_START = date(2026, 11, 25)          # 데모 기준일 (이 날 이전 6주가 주문 이력)

# ---------------------------------------------------------------------------- 매장·메뉴
def M(menu_id, name, price, prep, eat, walk, protein, sugar, tags):
    return {"menu_id": menu_id, "menu_name": name, "price_krw": price, "prep_min": prep,
            "eat_time_min": eat, "walkable": walk, "protein_g": protein, "sugar_g": sugar, "tags": tags}


STORES = [
    {"store_id": "S01", "store_name": "모닝카페 여의도역 3번 출구점", "station": "여의도", "exit": "3",
     "open": "07:00", "close": "20:00", "menu": [
        M("M01", "에그 샌드위치 + 아메리카노", 7200, 4, 8, False, 14, 5, ["든든"]),
        M("M02", "햄치즈 토스트 + 라떼", 6800, 4, 7, False, 13, 8, ["든든", "따뜻"]),
        M("M03", "그릭요거트 + 바나나", 6500, 2, 3, True, 12, 14, ["가벼움"]),
        M("M04", "에그 브리또", 5200, 3, 4, True, 13, 3, ["든든", "단백질"]),
        M("M05", "바나나 + 두유", 3800, 1, 2, True, 7, 18, ["가벼움"]),
        M("M06", "단호박 수프 + 모닝빵", 6200, 3, 9, False, 6, 9, ["따뜻"]),
        M("M07", "닭가슴살 샐러드볼 + 라떼", 9800, 5, 15, False, 28, 9, ["든든", "단백질"]),
        M("M08", "프로틴 쉐이크", 4500, 2, 2, True, 20, 6, ["단백질", "가벼움"]),
    ]},
    {"store_id": "S02", "store_name": "그린볼 강남역 11번 출구점", "station": "강남", "exit": "11",
     "open": "07:30", "close": "21:00", "menu": [
        M("M11", "퀴노아 샐러드볼", 8900, 5, 12, False, 18, 6, ["든든", "단백질"]),
        M("M12", "통밀 베이글 + 크림치즈", 4800, 2, 5, True, 9, 7, ["가벼움"]),
        M("M13", "따뜻한 오트밀 + 견과", 5900, 3, 8, False, 10, 8, ["따뜻", "든든"]),
        M("M14", "두부 김밥 한 줄", 3900, 2, 4, True, 11, 3, ["든든"]),
        M("M15", "삶은 달걀 2알 + 두유", 3300, 1, 2, True, 15, 6, ["가벼움", "단백질"]),
    ]},
    {"store_id": "S03", "store_name": "아침빵집 신림역 4번 출구점", "station": "신림", "exit": "4",
     "open": "07:00", "close": "19:00", "menu": [
        M("M21", "소시지 롤 + 우유", 4300, 2, 4, True, 10, 9, ["든든"]),
        M("M22", "고구마 스틱 + 두유", 3500, 1, 3, True, 6, 15, ["가벼움"]),
        M("M23", "치킨 랩", 5600, 3, 5, True, 17, 4, ["든든", "단백질"]),
        M("M24", "따뜻한 감자 수프", 4900, 3, 8, False, 5, 6, ["따뜻"]),
        M("M25", "바나나 + 우유", 2900, 1, 2, True, 8, 16, ["가벼움"]),
    ]},
]

# ---------------------------------------------------------------------------- 사용자 루틴
# favorites: 평소 자주 먹는 메뉴와 가중치 / weekday_pref: 요일별(0=월) 선호
ROUTINES = {
    "u1": {"persona": "정시 출근 직장인", "wake_at": "07:10", "depart_at": "08:15",
           "line": "5호선", "from_station": "까치산", "to_station": "여의도",
           "walk_home_min": 7, "ride_min": 18, "walk_to_store_min": 4, "store_id": "S01",
           "budget_krw": 8000, "first_event_default": "09:00",
           "favorites": {"M01": 4, "M03": 3, "M04": 2, "M02": 1}, "weekday_pref": {"0": "M01", "4": "M02"}},
    "u2": {"persona": "유연근무 직장인", "wake_at": "07:40", "depart_at": "08:50",
           "line": "9호선", "from_station": "가양", "to_station": "여의도",
           "walk_home_min": 6, "ride_min": 15, "walk_to_store_min": 5, "store_id": "S01",
           "budget_krw": 10000, "first_event_default": "10:00",
           "favorites": {"M07": 3, "M08": 3, "M04": 2, "M06": 1}, "weekday_pref": {"2": "M07"}},
    "u3": {"persona": "대학생 (요일별 시간표)", "wake_at": "07:30", "depart_at": "08:20",
           "line": "2호선", "from_station": "신림", "to_station": "강남",
           "walk_home_min": 5, "ride_min": 22, "walk_to_store_min": 3, "store_id": "S02",
           "budget_krw": 7000, "first_event_default": "09:00",
           "favorites": {"M14": 4, "M12": 3, "M13": 2}, "weekday_pref": {"1": "M13", "3": "M13"}},
}
GETTING_READY_MIN = 32


def _hm(t: str) -> int:
    h, m = t.split(":")
    return int(h) * 60 + int(m)


def _fmt(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _weekdays(start: date, n_days: int):
    for i in range(n_days):
        d = start + timedelta(days=i)
        if d.weekday() < 5:
            yield d


def menus_of(store_id: str) -> dict[str, dict]:
    s = next(s for s in STORES if s["store_id"] == store_id)
    return {m["menu_id"]: m for m in s["menu"]}


def fits_time(m: dict, available: int) -> bool:
    """여유 시간 규칙 (ml/menu_ranker.py, agent/tools.py, 평가 스크립트와 동일)"""
    return m["eat_time_min"] <= available and (available >= 5 or m["walkable"])


# ---------------------------------------------------------------------------- 생성기
def gen_calendar(rng: random.Random) -> dict:
    cal = {}
    for uid, r in ROUTINES.items():
        days = {}
        for d in _weekdays(DEMO_START, 14):
            alarm = _hm(r["wake_at"])
            event = {"at": r["first_event_default"], "place": "office", "title": "업무 시작"}
            note = None
            roll = rng.random()
            if roll < 0.2:                                   # 늦잠
                alarm += 30
                note = "늦잠"
            elif roll < 0.3:                                 # 외근 / 이른 회의
                event = {"at": "08:40", "place": "client", "title": "이른 미팅"}
                note = "이른 일정"
            if uid == "u3":                                   # 대학생: 요일별 1교시 유무
                if d.weekday() in (1, 3):
                    event = {"at": "10:30", "place": "campus", "title": "2교시 수업"}
                    alarm += 60
                    note = note or "1교시 없음"
                else:
                    event = {"at": "09:00", "place": "campus", "title": "1교시 수업"}
            days[d.isoformat()] = {"alarm": _fmt(alarm), "first_event": event, "note": note}
        cal[uid] = days
    # 데모 고정일: u1 11/25 = 평범, 11/26 = 늦잠 (발표 시나리오와 맞춤)
    cal["u1"]["2026-11-25"].update(alarm="07:10", note=None)
    cal["u1"]["2026-11-26"].update(alarm="07:40", note="늦잠")
    return cal


def gen_orders(rng: random.Random) -> list[dict]:
    rows = []
    start = DEMO_START - timedelta(days=70)
    for uid, r in ROUTINES.items():
        menus = menus_of(r["store_id"])
        for d in _weekdays(start, 70):
            if rng.random() < 0.12:                          # 안 먹은 날
                continue
            rain = rng.random() < 0.25
            late = rng.random() < 0.18
            wake = _hm(r["wake_at"]) + (30 if late else rng.randint(-10, 10))
            available = max(_hm(r["depart_at"]) - wake - GETTING_READY_MIN, 0)
            ok = {k: m for k, m in menus.items() if fits_time(m, available)}
            if not ok:                                       # 먹을 시간이 아예 없던 날 = 안 먹음
                continue
            w = {k: r["favorites"].get(k, 0.4) for k in ok}
            pref = r["weekday_pref"].get(str(d.weekday()))
            if pref in w:
                w[pref] += 5
            if rain:
                for k in w:
                    if "따뜻" in ok[k]["tags"]:
                        w[k] += 3
            menu_id = rng.choices(list(w), weights=list(w.values()))[0]
            rows.append({"date": d.isoformat(), "user_id": uid, "weekday": d.weekday(),
                         "weather": "rain" if rain else "clear", "available_min": available,
                         "menu_id": menu_id, "store_id": r["store_id"]})
    return sorted(rows, key=lambda x: (x["date"], x["user_id"]))


def gen_wait_log(rng: random.Random) -> list[dict]:
    base = {"S01": 2.5, "S02": 3.5, "S03": 1.5}
    rows = []
    start = DEMO_START - timedelta(days=60)
    for i in range(60):
        d = start + timedelta(days=i)
        weekday = d.weekday()
        rain_day = rng.random() < 0.25
        for store_id in base:
            n = 45 if weekday < 5 else 15
            for _ in range(n):
                minute = rng.randint(7 * 60, 10 * 60)
                peak = 1.0 if 8 * 60 + 20 <= minute <= 8 * 60 + 50 else 0.0
                lam = (3.5 if weekday < 5 else 1.5) + 4 * peak + (1 if rain_day else 0)
                queue = min(int(rng.expovariate(1 / lam)), 15)
                items = rng.choice([1, 1, 1, 2, 2, 3])
                wait = (base[store_id] + 0.9 * queue + 0.8 * (items - 1)
                        + 1.5 * peak + (0.8 if rain_day else 0) + rng.gauss(0, 0.8))
                rows.append({"date": d.isoformat(), "store_id": store_id, "weekday": weekday,
                             "minute_of_day": minute, "queue_len": queue, "n_items": items,
                             "rain": int(rain_day), "wait_min": round(max(wait, 0.5), 1)})
    return rows


DELAY_TEMPLATES = [
    "[{line}] 신호장애로 열차 운행이 약 {d}분 지연되고 있습니다.",
    "{line} 상행선 열차가 차량 고장으로 {d}분가량 늦어지고 있습니다 ({h}시 {mm}분 기준)",
    "({h}시 {mm}분 현재) {line} 서행 운행 중, 도착이 {d}분 정도 지연됩니다.",
    "{line} 하행 출입문 고장 조치로 열차가 최대 {d}분 지연 운행 중입니다.",
    "[안내] {line} 승객 안전 조치로 {d}분 내외 지연이 예상됩니다. 이용에 참고 바랍니다.",
]


def gen_delay_notices(rng: random.Random) -> list[dict]:
    lines = ["2호선", "5호선", "9호선", "신분당선"]
    out = []
    for i in range(18):
        line = rng.choice(lines)
        user_line = rng.choice(["2호선", "5호선", "9호선"])
        d = rng.choice([3, 5, 7, 10, 12, 15, 20])
        h, mm = rng.choice([(7, 30), (7, 45), (8, 10), (8, 25)])
        text = DELAY_TEMPLATES[i % len(DELAY_TEMPLATES)].format(line=line, d=d, h=h, mm=mm)
        out.append({"text": text, "user_line": user_line,
                    "label": {"line": line, "section": None, "delay_min": d,
                              "affects_user": line == user_line}})
    # 지연이 아닌 공지 2개 (지연 0분으로 읽어야 정답)
    out.append({"text": "[5호선] 08시 15분부터 열차 운행이 정상화되었습니다.", "user_line": "5호선",
                "label": {"line": "5호선", "section": None, "delay_min": 0, "affects_user": False}})
    out.append({"text": "2호선 강남역 엘리베이터 점검 안내 (07시 30분~09시 00분)", "user_line": "2호선",
                "label": {"line": "2호선", "section": None, "delay_min": 0, "affects_user": False}})
    rng.shuffle(out)
    return out


SUBWAY_MOCK = {
    "normal": {"notice_text": "", "delay_min": 0},
    "delay_5": {"notice_text": "[5호선] 신호장애로 열차 운행이 약 5분 지연되고 있습니다.", "delay_min": 5},
    "delay_15": {"notice_text": "[5호선] 차량 고장으로 열차가 약 15분 지연 운행 중입니다 (7시 50분 기준)",
                 "delay_min": 15},
}


def _write_csv(path: Path, rows: list[dict]):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    rng = random.Random(SEED)
    (OUT / "stores.json").write_text(json.dumps(STORES, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "routine.json").write_text(json.dumps(ROUTINES, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / "calendar_mock.json").write_text(json.dumps(gen_calendar(rng), ensure_ascii=False, indent=2), encoding="utf-8")
    orders = gen_orders(rng)
    _write_csv(OUT / "orders.csv", orders)
    waits = gen_wait_log(rng)
    _write_csv(OUT / "wait_log.csv", waits)
    notices = gen_delay_notices(rng)
    (OUT / "delay_notices.jsonl").write_text("\n".join(json.dumps(n, ensure_ascii=False) for n in notices) + "\n",
                                             encoding="utf-8")
    (OUT / "subway_mock.json").write_text(json.dumps(SUBWAY_MOCK, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"생성 완료: 매장 {len(STORES)}곳, 사용자 {len(ROUTINES)}명, 주문 {len(orders)}건, "
          f"대기 기록 {len(waits)}건, 지연 공지 {len(notices)}개 → {OUT}")


if __name__ == "__main__":
    main()
