import os
import json
import urllib.request
import urllib.error
from fastapi import FastAPI
from pydantic import BaseModel
from google import genai
from dotenv import load_dotenv
from fastapi.responses import FileResponse, JSONResponse

load_dotenv()                    # .env 파일에서 키를 읽어옴 (Client보다 먼저 실행)

app = FastAPI()                  # 서버 본체. 주문을 받는 가게
AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini")   # gemini(기본) 또는 ollama
MODEL = "gemini-3.5-flash-lite"    # 쓸 Gemini 모델 이름
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")   # 내 컴퓨터 Ollama 모델 이름
client = genai.Client() if AI_PROVIDER == "gemini" else None   # ollama일 땐 구글 키가 없어도 됨

with open("rangtoon.md", encoding="utf-8") as f:    # 랑툰 설명서 파일을 읽어서
    GUIDE = f.read()                                  # GUIDE에 담아둠 (서버 켤 때 한 번)

class ChatRequest(BaseModel):    # 주문서 양식: message라는 글자 하나가 와야 함
    message: str

@app.post("/chat")               # /chat 주소로 주문이 오면 아래 함수 실행
def chat(req: ChatRequest):
    prompt = f"""너는 랑툰 앱의 도움말 챗봇이야. 사용자는 아래 자료를 볼 수 없으니, 답할 때 "설명서"나 "자료"라는 말은 쓰지 마.
자료에서 알 수 있는 내용은 친절하게 풀어서 답해줘.
자료로 알 수 없는 질문은 아는 척하지 말고 "그건 제가 잘 몰라요"라고 말한 뒤, 물어볼 만한 질문 예시를 두 개 알려줘.
별표(**)나 # 같은 기호는 쓰지 말고 일반 글자로만 짧게 답해줘.

[자료]
{GUIDE}

[질문]
{req.message}"""
    if AI_PROVIDER == "ollama":
        # 내 컴퓨터의 Ollama에게 같은 prompt(설명서+질문)를 보냄. stream false = 답이 다 완성되면 한 번에 받기
        body = json.dumps({
            "model": OLLAMA_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }).encode("utf-8")
        request = urllib.request.Request(
            "http://localhost:11434/api/chat", data=body,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=120) as r:   # 120초까지만 기다림
                reply = json.loads(r.read().decode("utf-8"))["message"]["content"]
        except urllib.error.HTTPError:
            raise                                                      # Ollama가 켜져 있는데 낸 에러(예: 모델 없음)는 꺼짐으로 착각하지 않게 그대로 둠
        except (TimeoutError, urllib.error.URLError, ConnectionError) as e:
            reason = e.reason if isinstance(e, urllib.error.URLError) else e
            if isinstance(reason, TimeoutError):                       # 시간이 넘음
                return JSONResponse(status_code=504, content={"error": "답이 너무 오래 걸려요. 잠시 후 다시 해주세요."})
            return JSONResponse(status_code=503, content={"error": "내 컴퓨터 AI(Ollama)가 꺼져 있어요. Ollama를 켜고 다시 질문해주세요."})   # 연결 안 됨(꺼짐)
        return {"reply": reply}
    response = client.models.generate_content(model=MODEL, contents=prompt)   # 설명서+질문을 같이 보냄
    return {"reply": response.text}   # AI의 답을 reply에 담아 돌려줌

@app.get("/")
def home():
    return FileResponse("index.html")