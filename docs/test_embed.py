import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

texts = [
    "Flask 서버가 안 켜져요",         # 질문 역할
    "python app.py 실행 시 포트 오류",  # 의미가 비슷한 글
    "오늘 점심은 김치찌개",             # 전혀 상관없는 글
]

result = client.models.embed_content(
    model="gemini-embedding-001",       # 글을 숫자로 바꾸는 모델
    contents=texts,
)
vectors = [e.values for e in result.embeddings]   # 글마다 숫자 목록 하나씩
print("숫자 개수:", len(vectors[0]))


def cosine(a, b):
    """두 숫자 목록이 얼마나 닮았는지 (1에 가까울수록 비슷)"""
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(y * y for y in b) ** 0.5
    return dot / (na * nb)


print("비슷한 글:", cosine(vectors[0], vectors[1]))
print("상관없는 글:", cosine(vectors[0], vectors[2]))