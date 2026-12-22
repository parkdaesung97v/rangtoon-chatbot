# 랑툰 도움말 챗봇

랑툰(웹툰·소설 기록 앱)의 사용법을 알려주는 도움말 챗봇입니다.

## 만든 방식

- 서버(FastAPI)가 시작할 때 `rangtoon.md`(사용법 문서)를 한 번 읽어 둡니다.
- 질문이 올 때마다 "안내 문구 + 사용법 문서 + 질문"을 합쳐 Gemini API에 보내고, 받은 답을 돌려줍니다.
- 문서에 없는 질문은 아는 척하지 않고 모른다고 답하도록 안내 문구에 적어 두었습니다.

## 실행 방법

1. 가상환경을 만들고 켭니다.

   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. 패키지를 설치합니다.

   ```
   pip install -r requirements.txt
   ```

3. `.env.example`을 참고해 `.env` 파일을 만들고, `GEMINI_API_KEY=` 뒤에 본인의 API 키를 적습니다.

   ```
   copy .env.example .env
   ```

4. 서버를 실행합니다.

   ```
   uvicorn main:app --reload
   ```

5. 브라우저에서 `http://127.0.0.1:8000` 에 접속합니다.

## 내 컴퓨터 AI(Ollama)로 바꾸기

`.env` 에 `AI_PROVIDER=ollama` 를 적으면 Gemini 대신 내 컴퓨터의 Ollama(기본 모델 `qwen2.5:7b`)를 씁니다. 두 방식의 비교는 `compare.md` 에 있습니다.

## 한계와 다음 계획

- 지금은 사용법만 답할 수 있고, 사용자의 기록은 읽지 못합니다.
- 문서가 많아지면 매번 전체를 보내기 어려우므로, 질문과 관련된 부분만 찾아 보내는 검색(RAG)을 붙일 계획입니다.
- 그다음에는 로그인한 사용자의 기록과 연동할 계획입니다.

## 참고

AI(Claude Code)의 도움을 받아 만들었고, 코드를 읽고 직접 쳐 보며 공부했습니다.
