from fastapi import FastAPI
from pydantic import BaseModel
from google import genai
from dotenv import load_dotenv
from fastapi.responses import FileResponse

load_dotenv()                    # .env 파일에서 키를 읽어옴 (Client보다 먼저 실행)

app = FastAPI()                  # 서버 본체. 주문을 받는 가게
client = genai.Client()          # 구글 AI와 연결. 키는 환경변수에서 알아서 읽음
MODEL = "gemini-3.5-flash-lite"    # 쓸 AI 모델 이름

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
    response = client.models.generate_content(model=MODEL, contents=prompt)   # 설명서+질문을 같이 보냄
    return {"reply": response.text}   # AI의 답을 reply에 담아 돌려줌

@app.get("/")
def home():
    return FileResponse("index.html")