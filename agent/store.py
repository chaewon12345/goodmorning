
"""에이전트 쪽 주문 메모 (order_id 발급, 지연 시 재계획용).
PostgreSQL에 주문 데이터를 저장한다.
"""
from __future__ import annotations

import os
from functools import lru_cache

import psycopg

from contracts import OrderPlan


@lru_cache
def _db() -> psycopg.Connection:
    db_uri = os.getenv("DATABASE_URL")

    if not db_uri:
        raise RuntimeError("DATABASE_URL 환경 변수가 설정되지 않았습니다.")

    con = psycopg.connect(db_uri, autocommit=True)
    return con


@lru_cache
def _ensure_schema() -> None:
    con = _db()

    con.execute("""
        CREATE SEQUENCE IF NOT EXISTS agent_order_id_seq
        START WITH 1001
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS agent_orders (
            seq BIGSERIAL PRIMARY KEY,
            order_id TEXT UNIQUE NOT NULL,
            thread_id TEXT NOT NULL,
            body TEXT NOT NULL
        )
    """)


def next_order_id() -> str:
    _ensure_schema()
    row = _db().execute(
        "SELECT nextval('agent_order_id_seq')"
    ).fetchone()

    return str(row[0])


def save_order(order: OrderPlan, thread_id: str) -> None:
    _ensure_schema()

    _db().execute(
        """
        INSERT INTO agent_orders (order_id, thread_id, body)
        VALUES (%s, %s, %s)
        ON CONFLICT (order_id)
        DO UPDATE SET
            thread_id = EXCLUDED.thread_id,
            body = EXCLUDED.body
        """,
        (order.order_id, thread_id, order.model_dump_json()),
    )


def get_order(order_id: str) -> tuple[OrderPlan, str] | None:
    _ensure_schema()

    row = _db().execute(
        """
        SELECT body, thread_id
        FROM agent_orders
        WHERE order_id = %s
        """,
        (order_id,),
    ).fetchone()

    if not row:
        return None

    return OrderPlan.model_validate_json(row[0]), row[1]
