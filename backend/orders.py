"""Read-only-by-default mirror of the agent's confirmed orders for browser polling.

The agent owns recommendation/confirmation and order IDs. The API only mirrors
AgentReply.order after ordered/replanned; it does not create an extra order.
"""
from __future__ import annotations

import json
import os
import sqlite3
from pathlib import Path
from threading import RLock

from contracts import OrderPlan

_DEFAULT_DB = Path(__file__).resolve().parents[1] / "runtime" / "web_orders.sqlite3"
_LOCK = RLock()


def _connection() -> sqlite3.Connection:
    path = Path(os.getenv("MORNING_DB_PATH", str(_DEFAULT_DB)))
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path), timeout=15)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS orders (
        order_id TEXT PRIMARY KEY,
        thread_id TEXT NOT NULL,
        status TEXT NOT NULL,
        payload TEXT NOT NULL,
        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""")
    return con


def save_order(plan: OrderPlan, thread_id: str) -> str:
    """Idempotent mirror keyed by agent-issued order_id."""
    if not plan.order_id or plan.status == "proposed":
        raise ValueError("승인된 주문만 저장할 수 있습니다")
    with _LOCK, _connection() as con:
        con.execute("""INSERT INTO orders(order_id,thread_id,status,payload)
           VALUES(?,?,?,?) ON CONFLICT(order_id) DO UPDATE SET
           thread_id=excluded.thread_id, status=excluded.status,
           payload=excluded.payload, updated_at=CURRENT_TIMESTAMP""",
           (plan.order_id, thread_id, plan.status, plan.model_dump_json()))
    return plan.order_id


def get_order(order_id: str) -> OrderPlan | None:
    with _LOCK, _connection() as con:
        row = con.execute("SELECT payload FROM orders WHERE order_id=?", (order_id,)).fetchone()
    return OrderPlan.model_validate_json(row["payload"]) if row else None


def update_order(plan: OrderPlan, thread_id: str) -> str:
    """Mirror recalculated plan; never claim the real store acknowledged a change."""
    return save_order(plan, thread_id)
