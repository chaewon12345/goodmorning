"""매장 대기 + 제조 시간 예측.

predict_wait_min(store_id, at, menu_ids) -> float (분)
  - 주문 시점에는 매장 대기열 길이를 모르므로, 매장·요일·시각·메뉴 수로 예측한다.
  - 모델: scikit-learn HistGradientBoostingRegressor (LightGBM과 같은 계열, 맥에서 추가 설치 없이 동작)
  - 학습: python -m ml.wait_model  → ml/models/wait_model.joblib
    모델 파일이 없으면 처음 호출할 때 자동으로 학습한다.
"""
from __future__ import annotations

from datetime import datetime
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "wait_log.csv"
MODEL_PATH = ROOT / "ml" / "models" / "wait_model.joblib"
STORES = ["S01", "S02", "S03"]


def _features(store_id, weekday, minute_of_day, n_items, rain) -> list[float]:
    onehot = [1.0 if store_id == s else 0.0 for s in STORES]
    return onehot + [weekday, minute_of_day, n_items, rain]


def train(cutoff_quantile: float | None = None) -> dict:
    """cutoff_quantile을 주면 날짜 앞쪽만 학습 (평가 스크립트의 분할과 맞춤: 0.8)"""
    df = pd.read_csv(DATA, parse_dates=["date"])
    if cutoff_quantile is not None:
        df = df[df.date < df.date.quantile(cutoff_quantile)]
    X = np.array([_features(r.store_id, r.weekday, r.minute_of_day, r.n_items, r.rain) for r in df.itertuples()])
    y = df.wait_min.to_numpy()
    model = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=31, random_state=0)
    model.fit(X, y)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    bundle = {"model": model, "trained_rows": len(df)}
    joblib.dump(bundle, MODEL_PATH)
    return bundle


@lru_cache
def _bundle():
    if MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    return train(cutoff_quantile=0.8)


def predict_wait_min(store_id: str, at: datetime, menu_ids: list[str], rain: bool = False) -> float:
    x = np.array([_features(store_id, at.weekday(), at.hour * 60 + at.minute, len(menu_ids), int(rain))])
    return float(max(_bundle()["model"].predict(x)[0], 0.5))


if __name__ == "__main__":
    b = train(cutoff_quantile=0.8)
    print(f"학습 완료: {b['trained_rows']}행 → {MODEL_PATH}")
