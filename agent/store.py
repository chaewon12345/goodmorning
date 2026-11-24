"""에이전트 쪽 주문 메모 (order_id 발급, 지연 시 재계획용).
백엔드는 AgentReply의 order를 자기 DB에 따로 저장한다 (order_id 기준 덮어쓰기)."""
from __future__ import annotations

import os
import sqlite3
from functools import lru_cache
from pathlib import Path

from contracts import OrderPlan

DB_PATH = Path(os.getenv("AGENT_DB", Path(__file__).resolve().parents[1] / "agent.db"))


@lru_cache
def _db() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.execute("CREATE TABLE IF NOT EXISTS agent_orders "
                "(seq INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT UNIQUE, thread_id TEXT, body TEXT)")
    return con


def next_order_id() -> str:
    row = _db().execute("SELECT COALESCE(MAX(seq), 0) FROM agent_orders").fetchone()
    return str(1001 + row[0])


def save_order(order: OrderPlan, thread_id: str) -> None:
    con = _db()
    con.execute("INSERT INTO agent_orders(order_id, thread_id, body) VALUES(?,?,?) "
                "ON CONFLICT(order_id) DO UPDATE SET body=excluded.body",
                (order.order_id, thread_id, order.model_dump_json()))
    con.commit()


def get_order(order_id: str) -> tuple[OrderPlan, str] | None:
    row = _db().execute("SELECT body, thread_id FROM agent_orders WHERE order_id=?", (order_id,)).fetchone()
    return (OrderPlan.model_validate_json(row[0]), row[1]) if row else None
