# 모닝모닝

LangGraph 기반 아침 루틴 에이전트와 React 웹 화면을 연결한 앱입니다. 로컬에서 실행하려면 Python용 API 서버와 프론트엔드 개발 서버를 각각 실행합니다.

## 필요한 API 키

- `GOOGLE_API_KEY`: Gemini 모델을 사용하는 데 필요합니다. [Google AI Studio](https://aistudio.google.com/apikey)에서 발급하세요.
- `LANGSMITH_API_KEY`: 선택 항목입니다. LangSmith에 평가 결과를 기록할 때만 필요하며, 웹 앱을 실행하는 데는 필요하지 않습니다.

앱 실행에 필요한 키는 Google 키 하나입니다. 두 키를 모두 설정하면 Gemini 에이전트를 실행하고, 별도로 평가 결과를 LangSmith에 기록할 수 있습니다.

## 준비

필요한 도구: Node.js 22, pnpm 10, Python 3.

저장소 루트에서 환경 파일을 만듭니다.

```bash
cp .env.example .env
```

`.env`에서 `AGENT_MODE=stub`을 `AGENT_MODE=graph`로 바꾸고, 발급한 키를 입력합니다. LangSmith 키는 평가 기록 기능을 사용할 때만 추가하면 됩니다.

```dotenv
AGENT_MODE=graph
GOOGLE_API_KEY=여기에_Google_AI_Studio_키
LANGSMITH_API_KEY=여기에_LangSmith_키
```

실제 키는 저장소에 커밋하거나 채팅·스크린샷에 포함하지 마세요. `.env`는 Git에서 제외됩니다.

## 설치 및 실행

저장소 루트에서 의존성을 설치합니다.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-web.txt
pnpm install
```

터미널을 두 개 열고, 둘 다 저장소 루트에서 실행합니다.

터미널 1 — FastAPI 에이전트 서버:

```bash
source .venv/bin/activate
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

터미널 2 — React 프론트엔드:

```bash
pnpm dev
```

브라우저에서 <http://localhost:8443>을 엽니다. 프론트엔드는 `/morning`, `/orders`, `/demo` 요청을 로컬 FastAPI 서버로 전달합니다.

API가 그래프 모드로 실행됐는지 확인하려면 <http://127.0.0.1:8000/health>를 열어 다음 응답을 확인하세요.

```json
{"ok":true,"mode":"graph"}
```

## 오프라인 스텁 모드

외부 모델 API를 호출하지 않고 화면 연결만 확인하려면 `.env`에 `AGENT_MODE=stub`을 설정하세요. 이 모드는 실제 LangGraph 에이전트를 실행하지 않습니다.
