"""Stub-mode contract and mirror storage integration checks."""
import os
import tempfile
from pathlib import Path

os.environ['AGENT_MODE'] = 'stub'
os.environ['MORNING_DB_PATH'] = str(Path(tempfile.gettempdir()) / 'goodmorning_test_web_orders.sqlite3')
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_four_endpoint_flow():
    started = client.post('/morning/start', json={'user_id': 'u1', 'date': '2026-11-27', 'woke_at': '07:40'})
    assert started.status_code == 200, started.text
    r = started.json()
    assert r['step'] == 'ask_breakfast'
    order_response = client.post('/morning/resume', json={'thread_id': r['thread_id'], 'answer': '평소대로'})
    assert order_response.status_code == 200, order_response.text
    r = order_response.json()
    assert r['step'] == 'ordered'
    oid = r['order']['order_id']
    assert oid
    current = client.get(f'/orders/{oid}')
    assert current.status_code == 200
    assert current.json()['order_id'] == oid
    later = client.post('/demo/delay', json={'order_id': oid, 'notice_text': '[5호선] 차량 고장으로 열차가 약 15분 지연 운행 중입니다'})
    assert later.status_code == 200, later.text
    assert later.json()['step'] == 'replanned'
    assert client.get(f'/orders/{oid}').json()['pickup_at'] == later.json()['order']['pickup_at']


def test_invalid_request_and_missing_order():
    assert client.post('/morning/start', json={'user_id': 'u1', 'date': '2026-11-27', 'woke_at': '99:99'}).status_code == 422
    assert client.get('/orders/missing-order-id').status_code == 404


def test_no_order_created_before_user_action():
    r = client.post('/morning/start', json={'user_id': 'u1', 'date': '2026-11-26', 'woke_at': '07:10'}).json()
    assert r['order'] is None
    skipped = client.post('/morning/resume', json={'thread_id': r['thread_id'], 'answer': '건너뛸래요'}).json()
    assert skipped['step'] == 'skipped'
