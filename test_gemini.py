import os
from dotenv import load_dotenv
from google import genai

load_dotenv()                                   # .env 파일을 읽어서 환경변수로 등록
api_key = os.getenv("GEMINI_API_KEY")           # 그중 GEMINI_API_KEY 값을 꺼냄

client = genai.Client(api_key=api_key)          # Gemini와 연결하는 객체 만들기

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",                  # 사용할 모델 이름
    contents="게시판 서비스에서 RAG가 뭔지 두 문장으로 설명해줘.",  # 보낼 질문
)

print(response.text)                            # 답변 글자만 출력