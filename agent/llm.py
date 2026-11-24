"""LLM이 하는 일 3가지: 추가 질문 답 → 메뉴 선택, 지연 공지 해석, 문장 다듬기(금지어 필터).

API 키가 없거나 DEMO_MODE=true 이면 규칙 기반 대체 로직으로 돌아간다 (발표장 네트워크 대비).
모델은 환경변수 LLM_MODEL 로 바꾼다. 예) openai:gpt-4o-mini, anthropic:claude-haiku-4-5
"""
from __future__ import annotations

import os
import re
from functools import lru_cache

from pydantic import BaseModel, Field

BANNED = ["결식", "위장병", "게으름", "강요"]


class MenuPick(BaseModel):
    menu_id: str = Field(description="후보 목록에 있는 menu_id 하나")
    reason: str = Field(description="고른 이유, 다정하고 담백한 해요체 한 문장")


class DelayInfo(BaseModel):
    line: str = Field(description="노선 이름, 예: 2호선")
    delay_min: int = Field(description="지연 시간(분). 'N시 M분 기준' 같은 시각은 지연이 아님")
    affects_user: bool = Field(description="사용자가 타는 노선이고 지연이 있으면 true")


@lru_cache
def get_llm():
    """GOOGLE_API_KEY > OPENAI_API_KEY > ANTHROPIC_API_KEY 순서로 사용. 모델은 .env 의 LLM_MODEL 로 변경."""
    if os.getenv("DEMO_MODE", "false").lower() == "true":
        return None
    from langchain.chat_models import init_chat_model
    if os.getenv("GOOGLE_API_KEY"):
        model = os.getenv("LLM_MODEL", "google_genai:gemini-3.8-flash")
    elif os.getenv("OPENAI_API_KEY"):
        model = os.getenv("LLM_MODEL", "openai:gpt-4o-mini")
    elif os.getenv("ANTHROPIC_API_KEY"):
        model = os.getenv("LLM_MODEL", "anthropic:claude-haiku-4-5")
    else:
        return None
    # 20초 안에 답이 없으면 포기하고 규칙 기반으로 넘어감 (데모 중 멈춤 방지)
    return init_chat_model(model, temperature=0, timeout=20, max_retries=1)


def clean(text: str) -> str:
    """브랜드 금지어가 들어가면 부드러운 말로 바꾼다."""
    for w in BANNED:
        text = text.replace(w, "")
    return re.sub(r"\s{2,}", " ", text).strip()


# --------------------------------------------------------------------------- 1. 메뉴 선택
def pick_menu(free_text: str, candidates: list[dict]) -> MenuPick:
    """candidates: [{menu_id, menu_name, tags, eat_time_min, walkable, protein_g, sugar_g}] (이미 시간 조건 통과)"""
    llm = get_llm()
    if llm is not None:
        try:
            prompt = (
                "너는 아침 식사 앱 '모닝모닝'의 메뉴 고르는 담당이야. 사용자의 오늘 기분에 맞는 메뉴를 "
                "아래 후보 중에서 딱 하나 골라. 후보에 없는 menu_id는 절대 쓰지 마. "
                "이유는 다정하고 담백한 해요체 한 문장, 잔소리·칼로리 언급 금지.\n"
                f"사용자 말: {free_text}\n후보: {candidates}"
            )
            pick = llm.with_structured_output(MenuPick).invoke(prompt)
            if pick.menu_id in {c['menu_id'] for c in candidates}:
                pick.reason = clean(pick.reason)
                return pick
        except Exception as e:  # 네트워크·형식 오류 → 대체 로직
            print(f"[llm] pick_menu 실패, 규칙으로 대체: {type(e).__name__}: {str(e)[:150]}")
    return _pick_by_rule(free_text, candidates)


def _pick_by_rule(free_text: str, candidates: list[dict]) -> MenuPick:
    t = free_text or ""
    if any(k in t for k in ("든든", "배고", "단백")):
        c = max(candidates, key=lambda c: c["protein_g"])
        return MenuPick(menu_id=c["menu_id"], reason="든든한 메뉴를 원하셔서 단백질이 많은 걸로 골랐어요.")
    if any(k in t for k in ("달달", "단 거", "단거")):
        c = max(candidates, key=lambda c: c["sugar_g"])
        return MenuPick(menu_id=c["menu_id"], reason="달달한 게 당기신다고 해서 골랐어요.")
    c = min(candidates, key=lambda c: c["eat_time_min"])
    return MenuPick(menu_id=c["menu_id"], reason="가볍게 드실 수 있는 메뉴로 골랐어요.")


# --------------------------------------------------------------------------- 2. 지연 공지 해석
_DELAY_RE = re.compile(r"(?<![\d])(?<!시 )(\d+)\s*분")
_LINE_RE = re.compile(r"(\d+)\s*호선|(신분당선|경의중앙선|공항철도|수인분당선)")


def parse_delay(text: str, user_line: str) -> DelayInfo:
    llm = get_llm()
    if llm is not None:
        try:
            prompt = ("지하철 지연 공지를 읽고 노선, 지연 시간(분), 사용자 영향 여부를 뽑아. "
                      f"사용자가 타는 노선: {user_line}\n공지: {text}")
            return llm.with_structured_output(DelayInfo).invoke(prompt)
        except Exception as e:
            print(f"[llm] parse_delay 실패, 규칙으로 대체: {type(e).__name__}: {str(e)[:150]}")
    m = _LINE_RE.search(text)
    line = (f"{m.group(1)}호선" if m and m.group(1) else (m.group(2) if m else user_line))
    d = _DELAY_RE.search(text)
    delay = int(d.group(1)) if d else 0
    return DelayInfo(line=line, delay_min=delay, affects_user=(line == user_line and delay > 0))
