# 모닝모닝 — 하경 연결 담당 통합본

이 프로젝트는 연우의 **goodmorning-main** 에이전트 소스를 그대로 두고,
기존 Figma Make React 화면 + FastAPI 4개 라우트 + 주문 조회용 SQLite 미러를 추가한 버전입니다.
실제 결제/휴대폰 기본 알람/실시간 지하철 API와는 연결되지 않은 데모입니다.

## 새 PC / Windows PowerShell

GitHub의 최신 `main`에서 생성한 `frontend-integration` 브랜치에서 작업하세요.
이 통합본의 파일을 **저장소 루트**(contracts.py와 agent/가 있는 위치)에 복사하세요.
기존 `contracts.py`, `agent/`, `data/`, `ml/`은 변경하거나 덮어쓰지 마세요.

```powershell
cd C:\dev\goodmorning
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-web.txt
```

루트에 `.env`를 만드세요. 스텁 기능만 확인할 때에는 `AGENT_MODE=stub`로 시작하고,
실제 LangGraph로 전환할 때는 `AGENT_MODE=stub` 줄을 제거하세요.
Gemini API를 사용할 때 `GOOGLE_API_KEY`를 입력합니다. 네트워크 데모가
불안정하다면 `DEMO_MODE=true`를 통해 LLM만 규칙 기반으로 대체할 수 있습니다.
실제 모델 식별자는 `agent/llm.py`와 연우의 설정을 확인하세요.
`.env`는 GitHub에 올리지 마세요.

### 터미널 1 — 백엔드

```powershell
cd C:\dev\goodmorning
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

FastAPI 문서: http://127.0.0.1:8000/docs

### 터미널 2 — 프론트

```powershell
cd C:\dev\goodmorning
npm.cmd install
npm.cmd run dev
```

React: http://localhost:8443

### 자동 테스트

```powershell
$env:AGENT_MODE="stub"
.\.venv\Scripts\python.exe -m pytest tests/test_web_integration.py -q
```

현재 테스트는 스텁 경로를 대상으로 합니다. 실제 LangGraph/Gemini 호출,
브라우저 렌더링, 휴대전화 접속은 별도 확인이 필요합니다.

## 서비스 흐름

- 첫 화면: 웹앱 내 **알람 화면**. 07:10/07:48/07:55 또는 현재 KST 시각을 사용해 알람 해제
- `POST /morning/start`: `agent.interface.start(user_id, date, woke_at)` 호출
- `POST /morning/resume`: 답변을 `agent.interface.resume`에 전달
- `GET /orders/{order_id}`: 에이전트가 확정한 주문을 5초마다 조회
- `POST /demo/delay`: `[5호선] 차량 고장으로 열차가 약 15분 지연 운행 중입니다` 공지로 재계획

프론트는 `AgentReply.step`, `message`, `options`, `order`, `reason`에 따라 화면을 그립니다.
주문 번호는 에이전트가 생성합니다. 백엔드는 승인된 `ordered/replanned` 응답을
SQLite(`runtime/web_orders.sqlite3`)에 `order_id` 기준으로 **그대로 미러링**할 뿐,
추가 주문을 생성하지 않습니다. 실제 매장이 픽업 변경에 동의한 것으로 간주하지 마세요.

## 반드시 팀과 맞춰야 할 부분

현재 연우의 실제 에이전트 및 스텁은 첫 응답 `ask_breakfast`로
`평소대로/오늘은 다르게/건너뛸래요`를 표시합니다. **`평소대로`를 누르면 즉시 가상 주문**합니다.
사용자가 원했던 `알람 해제 → 메뉴 추천 → 주문/다른 메뉴/건너뛰기`는
현재 에이전트 계약과 다릅니다. UI만 바꿔서는 해결되지 않으며 에이전트와
명시적으로 합의해야 합니다. 해당 문제를 알리는 안내 문구를 UI에 표시했습니다.

'5호선' 지연의 노선 일치 판정도 Gemini/규칙 기반 코드를 기준으로
별도 테스트해야 합니다. 모의값이므로 픽업 정확도를 현실에 대해 보장하지 않습니다.

## Git 반영

이 ZIP은 Git 저장소 자체를 포함하지 않습니다. GitHub 프로젝트에 코드를 덮어씌운 다음:

```powershell
git status
git add backend src public .figma index.html package.json pnpm-lock.yaml tsconfig.json vite.config.ts tests requirements-web.txt README_INTEGRATION.md .env.example
# 추가 파일이 없거나 .figma 폴더가 없다면 해당 이름은 git add에서 제외하세요.
git commit -m "feat: connect Figma React to goodmorning agent API"
git push -u origin frontend-integration
```

실제 `git status`로 변경 파일을 확인한 뒤 커밋하세요. 런타임 DB/가상환경/키 파일은 제외하세요.
