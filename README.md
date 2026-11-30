# 모닝모닝

LangGraph 기반 아침 루틴 에이전트와 React 웹 화면을 연결한 앱입니다. 로컬에서 실행하려면 PostgreSQL, FastAPI 서버, 프론트엔드 개발 서버가 필요합니다.

## 필요한 키와 설정

- `GOOGLE_API_KEY`: Gemini 에이전트 실행에 필요한 API 키입니다. [Google AI Studio](https://aistudio.google.com/apikey)에서 발급하세요.
- `LANGSMITH_API_KEY`: 선택 항목입니다. LangSmith에 평가 결과를 기록할 때만 필요합니다.
- `DATABASE_URL`: 그래프 상태와 주문을 저장할 PostgreSQL 연결 문자열입니다. 사용할 PostgreSQL 인스턴스의 연결 정보를 설정하세요.

웹 앱의 LLM 기능에는 Google 키가 필요합니다. LangSmith 키는 웹 앱 실행에 필요하지 않습니다. `.env.example`을 복사해 `.env`를 만들고, 실제 키와 데이터베이스 연결 문자열을 채웁니다.

```bash
cp .env.example .env
```

`.env`에서 `AGENT_MODE=stub`을 `AGENT_MODE=graph`로 바꾸고 설정합니다.

```dotenv
AGENT_MODE=graph
DATABASE_URL=postgresql://사용자:비밀번호@호스트:5432/데이터베이스
GOOGLE_API_KEY=여기에_Google_AI_Studio_키
LANGSMITH_API_KEY=여기에_LangSmith_키
```

LangSmith 키는 평가 기록 기능을 사용할 때만 입력하면 됩니다. 실제 키나 데이터베이스 비밀번호를 저장소에 커밋하거나 채팅·스크린샷에 포함하지 마세요. `.env`는 Git에서 제외됩니다.

## 설치 및 실행

필요한 도구: Node.js 22, npm, Python 3, 연결 가능한 PostgreSQL.

저장소 루트에서 의존성을 설치합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-web.txt
npm ci
```

터미널을 두 개 열고, 둘 다 저장소 루트에서 실행합니다.

터미널 1 — FastAPI 에이전트 서버:

```bash
source .venv/bin/activate
python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000
```

터미널 2 — React 프론트엔드:

```bash
npm run dev
```

브라우저에서 <http://localhost:8443>을 엽니다. API 상태는 <http://127.0.0.1:8000/health>에서 확인할 수 있습니다.

프론트엔드는 Vite 프록시를 통해 `/api/start`, `/api/resume`, `/api/on-delay`, `/api/orders/{order_id}`를 호출합니다.

## 오프라인 스텁 모드

화면과 API 연결만 빠르게 확인하려면 `.env`에서 `AGENT_MODE=stub`을 유지하세요. 스텁 모드는 외부 모델과 PostgreSQL 없이 동작하며, 실제 LangGraph 에이전트를 실행하지 않습니다.
