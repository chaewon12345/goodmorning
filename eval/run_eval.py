"""모닝모닝 에이전트 성능 평가 스크립트.

평가 항목 5개
  1. 지연 공지 해석 정확도      (parse_delay)       - delay_notices.jsonl
  2. 메뉴 랭킹 Top-1 / Top-3    (rank_menus)        - orders.csv 마지막 1주 홀드아웃
  3. 여유 시간 초과 추천 비율   (rank_menus)        - 여유 시간 2~20분 격자, 목표 0%
  4. 대기시간 예측 MAE          (predict_wait_min)  - wait_log.csv 날짜 기준 뒤 20%
  5. 픽업 오차 시뮬레이션       (고정 vs 동적)      - 100일 아침

각 항목은 '우리 모델'과 '베이스라인'을 함께 계산해서 비교한다.
모델 모듈이 아직 없으면 베이스라인끼리만 돌아간다 (--baseline-only).

실행 예
  uv run python eval/run_eval.py --data data/ --out results/
  uv run python eval/run_eval.py --data data/ --baseline-only
  uv run python eval/run_eval.py --data data/ --langsmith      # 지연 해석을 LangSmith 실험으로도 기록
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

# 합격 기준 (계획서의 완료 기준과 맞춤). 팀에서 합의하면 여기만 바꾼다.
TARGETS = {
    "delay_exact_acc": 0.90,      # 지연 공지 20개 중 18개 이상 완전 정답
    "rank_top3": 0.60,            # 실제로 먹은 메뉴가 추천 3위 안
    "time_violation_rate": 0.0,   # 여유 시간보다 오래 걸리는 메뉴 추천 0건
}


# ---------------------------------------------------------------------------
# 1. 연결부: 팀 코드의 실제 함수 위치가 다르면 여기만 고친다.
# ---------------------------------------------------------------------------
def load_team_functions(baseline_only: bool):
    """(parse_delay, rank_menus, predict_wait_min)을 돌려준다. 없는 것은 None."""
    funcs = {"parse_delay": None, "rank_menus": None, "predict_wait_min": None}
    if baseline_only:
        return funcs
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    targets = {
        "parse_delay": ("agent.llm", "parse_delay"),
        "rank_menus": ("ml.menu_ranker", "rank_menus"),
        "predict_wait_min": ("ml.wait_model", "predict_wait_min"),
    }
    for key, (mod, name) in targets.items():
        try:
            module = __import__(mod, fromlist=[name])
            funcs[key] = getattr(module, name)
        except Exception as e:  # 아직 구현 전이면 베이스라인만 평가
            print(f"[안내] {mod}.{name} 를 불러오지 못해 베이스라인만 평가합니다 ({type(e).__name__})")
    return funcs


def make_context(user_id: str, date: str, available_min: int, walking_ok: bool = True):
    """TodayContext. contracts.py가 있으면 그걸 쓰고, 없으면 같은 필드의 간단한 객체."""
    fields = dict(
        user_id=user_id, date=date,
        woke_at=datetime.fromisoformat(f"{date}T07:10"),
        depart_at=datetime.fromisoformat(f"{date}T08:15"),
        destination="office", first_event_at=None,
        available_min=int(available_min), can_eat_walking=walking_ok,
        source="routine_default",
    )
    try:
        from contracts import TodayContext  # type: ignore
        return TodayContext(**fields)
    except Exception:
        return SimpleNamespace(**fields)


def candidate_ids(cands) -> list[str]:
    return [c.menu_id if hasattr(c, "menu_id") else c["menu_id"] for c in cands]


# ---------------------------------------------------------------------------
# 2. 데이터 로드
# ---------------------------------------------------------------------------
@dataclass
class Data:
    notices: list[dict]
    orders: pd.DataFrame
    menu: dict[str, dict]           # menu_id -> 메뉴 정보 (+ store_id)
    wait_log: pd.DataFrame


def load_data(root: Path) -> Data:
    notices = [json.loads(l) for l in (root / "delay_notices.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    orders = pd.read_csv(root / "orders.csv", parse_dates=["date"])
    stores = json.loads((root / "stores.json").read_text(encoding="utf-8"))
    menu = {}
    for s in stores:
        for m in s["menu"]:
            menu[m["menu_id"]] = {**m, "store_id": s["store_id"]}
    wait_log = pd.read_csv(root / "wait_log.csv", parse_dates=["date"])
    return Data(notices, orders, menu, wait_log)


# ---------------------------------------------------------------------------
# 3. 베이스라인 (비교 기준이자, 모델이 없을 때의 대체)
# ---------------------------------------------------------------------------
LINE_RE = re.compile(r"(\d+)\s*호선|(신분당선|경의중앙선|공항철도|수인분당선)")
MIN_RE = re.compile(r"(\d+)\s*분")


def baseline_parse_delay(text: str, user_line: str):
    """정규식 베이스라인: 노선명과 'N분'만 뽑는다."""
    m = LINE_RE.search(text)
    line = (f"{m.group(1)}호선" if m and m.group(1) else (m.group(2) if m else ""))
    mins = [int(x) for x in MIN_RE.findall(text)]
    delay = max(mins) if mins else 0
    return SimpleNamespace(line=line, section=None, delay_min=delay, affects_user=(line == user_line and delay > 0))


def baseline_rank(ctx, history: pd.DataFrame, menu: dict) -> list[str]:
    """빈도 베이스라인: 같은 사용자·같은 요일에 가장 많이 먹은 순. 시간 조건은 보지 않는다."""
    wd = pd.Timestamp(ctx.date).weekday()
    h = history[history.user_id == ctx.user_id]
    same = h[h.weekday == wd]
    counts = Counter(same.menu_id) + Counter(h.menu_id)  # 같은 요일 가중 + 전체
    ranked = [m for m, _ in counts.most_common()]
    return ranked + [m for m in menu if m not in ranked]


# ---------------------------------------------------------------------------
# 4. 평가 항목
# ---------------------------------------------------------------------------
def eval_delay(data: Data, parse_delay) -> dict:
    def score(fn):
        rows = []
        for n in data.notices:
            lab = n["label"]
            try:
                p = fn(n["text"], n["user_line"])
                ok_line = (p.line == lab["line"])
                ok_min = abs(int(p.delay_min) - int(lab["delay_min"])) <= 1   # ±1분 허용
                ok_aff = (bool(p.affects_user) == bool(lab["affects_user"]))
            except Exception:
                ok_line = ok_min = ok_aff = False
            rows.append((ok_line, ok_min, ok_aff, ok_line and ok_min and ok_aff, n["text"]))
        a = np.array([r[:4] for r in rows], dtype=float)
        return {
            "line_acc": a[:, 0].mean(), "delay_min_acc": a[:, 1].mean(),
            "affects_acc": a[:, 2].mean(), "exact_acc": a[:, 3].mean(),
            "n": len(rows), "failures": [r[4] for r in rows if not r[3]][:5],
        }

    out = {"baseline": score(baseline_parse_delay)}
    if parse_delay:
        out["model"] = score(parse_delay)
    return out


def split_orders(orders: pd.DataFrame):
    cut = orders.date.max() - pd.Timedelta(days=6)
    return orders[orders.date < cut], orders[orders.date >= cut]


def eval_ranking(data: Data, rank_menus) -> dict:
    train, test = split_orders(data.orders)

    def score(rank_fn):
        hit1 = hit3 = 0
        for r in test.itertuples():
            ctx = make_context(r.user_id, r.date.strftime("%Y-%m-%d"), r.available_min)
            ids = rank_fn(ctx, r.weather, train)
            hit1 += ids[:1] == [r.menu_id]
            hit3 += r.menu_id in ids[:3]
        n = max(len(test), 1)
        return {"top1": hit1 / n, "top3": hit3 / n, "n": len(test)}

    out = {"baseline": score(lambda c, w, h: baseline_rank(c, h, data.menu))}
    if rank_menus:
        out["model"] = score(lambda c, w, h: candidate_ids(call_rank(rank_menus, c, w, h)))
    return out


def call_rank(rank_menus, ctx, weather, history):
    """rank_menus가 history 인자를 받으면 학습 구간만 넘겨 누수를 막는다."""
    try:
        return rank_menus(ctx, weather, history=history)
    except TypeError:
        return rank_menus(ctx, weather)


def eval_time_violation(data: Data, rank_menus) -> dict:
    """여유 시간 격자에서 1위 추천이 '못 먹는 메뉴'인 비율. 목표 0%."""
    train, _ = split_orders(data.orders)
    users = sorted(data.orders.user_id.unique())
    grid = [2, 3, 4, 6, 10, 15, 20]
    date = data.orders.date.max().strftime("%Y-%m-%d")

    def violates(menu_id, avail):
        m = data.menu[menu_id]
        too_long = m["eat_time_min"] > avail
        must_walk = avail < 5 and not m["walkable"]
        return too_long or must_walk

    def score(rank_fn):
        bad, total, examples = 0, 0, []
        for u in users:
            for avail in grid:
                for weather in ("clear", "rain"):
                    ctx = make_context(u, date, avail)
                    top = rank_fn(ctx, weather, train)[0]
                    total += 1
                    if violates(top, avail):
                        bad += 1
                        if len(examples) < 5:
                            examples.append(f"{u} 여유 {avail}분 → {top} (먹는 데 {data.menu[top]['eat_time_min']}분)")
        return {"violation_rate": bad / total, "n": total, "examples": examples}

    out = {"baseline": score(lambda c, w, h: baseline_rank(c, h, data.menu))}
    if rank_menus:
        out["model"] = score(lambda c, w, h: candidate_ids(call_rank(rank_menus, c, w, h)))
    return out


def wait_split(wl: pd.DataFrame):
    cut = wl.date.quantile(0.8)
    return wl[wl.date < cut], wl[wl.date >= cut]


def eval_wait(data: Data, predict_wait_min) -> dict:
    train, test = wait_split(data.wait_log)
    # 베이스라인: 매장 × 시간대(시) 평균
    train = train.assign(hour=train.minute_of_day // 60)
    table = train.groupby(["store_id", "hour"]).wait_min.mean()
    store_mean = train.groupby("store_id").wait_min.mean()

    def base(r):
        return table.get((r.store_id, r.minute_of_day // 60), store_mean.get(r.store_id, train.wait_min.mean()))

    y = test.wait_min.to_numpy()
    out = {"baseline": {"mae": float(np.mean(np.abs([base(r) for r in test.itertuples()] - y))), "n": len(test)}}
    if predict_wait_min:
        preds = [predict_wait_min(r.store_id, r.date.replace(hour=r.minute_of_day // 60, minute=r.minute_of_day % 60), ["x"] * int(r.n_items))
                 for r in test.itertuples()]
        out["model"] = {"mae": float(np.mean(np.abs(np.array(preds) - y))), "n": len(test)}
    return out


def eval_pickup(data: Data, parse_delay, predict_wait_min, days: int = 100, seed: int = 7) -> dict:
    """100일 아침 시뮬레이션. 오차 = 음식 완성 시각 − 매장 도착 시각 (분).
    양수: 사용자가 매장에서 기다림 / 음수: 음식이 미리 나와 식음."""
    rng = np.random.default_rng(seed)
    _, test = wait_split(data.wait_log)
    test = test.reset_index(drop=True)
    store_mean = data.wait_log.groupby("store_id").wait_min.mean()
    parse = parse_delay or baseline_parse_delay
    walk_home, ride, walk_store, notice_after = 7, 18, 4, 5     # 분. routine.json 평균으로 바꿔도 됨

    errs = {"fixed": [], "dynamic": []}
    for _ in range(days):
        r = test.iloc[rng.integers(len(test))]
        u = rng.random()
        delay = 0 if u < 0.7 else int(rng.integers(3, 9)) if u < 0.9 else int(rng.integers(10, 21))
        arrival = walk_home + ride + delay + walk_store                      # 출발 0분 기준
        true_wait = float(r.wait_min)

        # 고정: 지연 모름, 매장 평균 대기시간
        fixed_prep = (walk_home + ride + walk_store) - store_mean[r.store_id] - 1
        errs["fixed"].append(fixed_prep + true_wait - arrival)

        # 동적: 대기시간 예측 + 출발 5분 뒤 지연 공지 해석 → 제조 전이면 재계획
        if predict_wait_min:
            at = r.date.replace(hour=int(r.minute_of_day) // 60, minute=int(r.minute_of_day) % 60)
            pred_wait = float(predict_wait_min(r.store_id, at, ["x"] * int(r.n_items)))
        else:
            pred_wait = float(store_mean[r.store_id])
        prep = (walk_home + ride + walk_store) - pred_wait - 1
        if delay > 0:
            notice = f"[2호선] 신호 장애로 상행 열차 운행이 약 {delay}분 지연되고 있습니다."
            p = parse(notice, "2호선")
            if p.affects_user and notice_after <= prep:                      # 아직 제조 전
                prep += int(p.delay_min)
        errs["dynamic"].append(prep + true_wait - arrival)

    def summary(e):
        e = np.array(e)
        return {"mae": float(np.mean(np.abs(e))), "user_wait_avg": float(np.mean(np.clip(e, 0, None))),
                "food_sitting_avg": float(np.mean(np.clip(-e, 0, None))), "within_2min": float(np.mean(np.abs(e) <= 2))}

    return {"fixed": summary(errs["fixed"]), "dynamic": summary(errs["dynamic"]), "days": days, "_errors": errs}


# ---------------------------------------------------------------------------
# 5. LangSmith (선택): 지연 해석을 실험으로 기록
# ---------------------------------------------------------------------------
def run_langsmith(data: Data, parse_delay):
    if not parse_delay:
        print("[LangSmith] parse_delay가 없어 건너뜁니다.")
        return
    try:
        from langsmith import Client, evaluate
    except ImportError:
        print("[LangSmith] `uv add langsmith` 후 LANGSMITH_API_KEY를 설정하세요.")
        return
    client, name = Client(), "morningmorning-delay-notices"
    if not client.has_dataset(dataset_name=name):
        ds = client.create_dataset(name)
        client.create_examples(
            inputs=[{"text": n["text"], "user_line": n["user_line"]} for n in data.notices],
            outputs=[n["label"] for n in data.notices], dataset_id=ds.id)

    def target(inputs):
        p = parse_delay(inputs["text"], inputs["user_line"])
        return {"line": p.line, "delay_min": int(p.delay_min), "affects_user": bool(p.affects_user)}

    def exact(run, example):
        o, ref = run.outputs, example.outputs
        ok = o["line"] == ref["line"] and abs(o["delay_min"] - ref["delay_min"]) <= 1 and o["affects_user"] == ref["affects_user"]
        return {"key": "exact_match", "score": int(ok)}

    evaluate(target, data=name, evaluators=[exact], experiment_prefix="parse-delay")
    print("[LangSmith] 실험 기록 완료 — LangSmith 화면의 Datasets & Experiments에서 확인")


# ---------------------------------------------------------------------------
# 6. 출력
# ---------------------------------------------------------------------------
def pct(x):
    return f"{x * 100:5.1f}%"


def report(res: dict):
    def row(name, base, model, fmt, target=None, higher_better=True):
        b, m = fmt(base), (fmt(model) if model is not None else "  —  ")
        verdict = ""
        if target is not None and model is not None:
            ok = model >= target if higher_better else model <= target
            verdict = "통과" if ok else "미달"
        print(f"  {name:<24}{b:>10}{m:>10}   {verdict}")

    d, k, t, w, p = res["delay"], res["ranking"], res["time"], res["wait"], res["pickup"]
    g = lambda part, key: part.get("model", {}).get(key)
    print("\n================ 모닝모닝 에이전트 평가 ================")
    print(f"  {'항목':<24}{'베이스라인':>10}{'모델':>10}   판정")
    row("지연 해석 완전 정답", d["baseline"]["exact_acc"], g(d, "exact_acc"), pct, TARGETS["delay_exact_acc"])
    row("  └ 지연 분 (±1분)", d["baseline"]["delay_min_acc"], g(d, "delay_min_acc"), pct)
    row("랭킹 Top-1", k["baseline"]["top1"], g(k, "top1"), pct)
    row("랭킹 Top-3", k["baseline"]["top3"], g(k, "top3"), pct, TARGETS["rank_top3"])
    row("여유 시간 초과 추천", t["baseline"]["violation_rate"], g(t, "violation_rate"), pct, TARGETS["time_violation_rate"], higher_better=False)
    mae_b, mae_m = w["baseline"]["mae"], g(w, "mae")
    row("대기시간 MAE (분)", mae_b, mae_m, lambda x: f"{x:6.2f}", mae_b, higher_better=False)
    print(f"\n  픽업 시뮬레이션 {p['days']}일        고정       동적")
    for key, label in [("mae", "오차 MAE (분)"), ("user_wait_avg", "사용자 대기 평균 (분)"),
                       ("food_sitting_avg", "음식 식는 시간 평균 (분)"), ("within_2min", "±2분 이내 비율")]:
        f = pct if key == "within_2min" else (lambda x: f"{x:6.2f}")
        print(f"  {label:<24}{f(p['fixed'][key]):>10}{f(p['dynamic'][key]):>10}")
    for title, part in [("지연 해석 실패 예", d.get("model", d["baseline"])["failures"]),
                        ("여유 시간 초과 예", t.get("model", t["baseline"])["examples"])]:
        if part:
            print(f"\n  {title}:")
            for x in part:
                print(f"    - {x}")
    print("========================================================\n")


def save(res: dict, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    errors = res["pickup"].pop("_errors")
    (out / f"eval_{stamp}.json").write_text(json.dumps(res, ensure_ascii=False, indent=2, default=float), encoding="utf-8")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        plt.rcParams["axes.unicode_minus"] = False
        fig, ax = plt.subplots(figsize=(7, 3.6))
        bins = np.arange(-15, 22, 1)
        ax.hist(errors["fixed"], bins=bins, alpha=0.55, label=f"fixed  MAE {res['pickup']['fixed']['mae']:.1f} min", color="#9AA0A6")
        ax.hist(errors["dynamic"], bins=bins, alpha=0.75, label=f"dynamic  MAE {res['pickup']['dynamic']['mae']:.1f} min", color="#E8A33D")
        ax.axvline(0, color="#333", lw=1)
        ax.set_xlabel("ready time - arrival time (min)   + user waits / - food sits")
        ax.set_ylabel("mornings")
        ax.set_title(f"Pickup timing error over {res['pickup']['days']} simulated mornings")
        ax.legend(frameon=False)
        fig.tight_layout()
        fig.savefig(out / f"pickup_error_{stamp}.png", dpi=160)
    except ImportError:
        print("[안내] matplotlib이 없어 그래프는 건너뜁니다.")
    print(f"결과 저장: {out}/eval_{stamp}.json (+ pickup_error_{stamp}.png)")


def main():
    ap = argparse.ArgumentParser(description="모닝모닝 에이전트 평가")
    ap.add_argument("--data", type=Path, default=Path("data"))
    ap.add_argument("--out", type=Path, default=Path("results"))
    ap.add_argument("--days", type=int, default=100)
    ap.add_argument("--baseline-only", action="store_true", help="팀 모델 없이 베이스라인만")
    ap.add_argument("--langsmith", action="store_true", help="지연 해석을 LangSmith 실험으로 기록")
    args = ap.parse_args()

    f = load_team_functions(args.baseline_only)
    data = load_data(args.data)
    res = {
        "delay": eval_delay(data, f["parse_delay"]),
        "ranking": eval_ranking(data, f["rank_menus"]),
        "time": eval_time_violation(data, f["rank_menus"]),
        "wait": eval_wait(data, f["predict_wait_min"]),
        "pickup": eval_pickup(data, f["parse_delay"], f["predict_wait_min"], days=args.days),
    }
    report(res)
    if args.langsmith:
        run_langsmith(data, f["parse_delay"])
    save(res, args.out)


if __name__ == "__main__":
    main()
