# Day 1 - 연습용 게시글 30개 넣기 (주제: 정글 Q&A)
from db import posts

# TODO 2. 게시글 데이터를 목록으로 만들기 (30개)
seed_posts = []
for i in range(1, 31):
    seed_posts.append({
        "title": f"연습 질문 {i}번",
        "body": f"{i}번째 연습 글의 본문입니다.",
        "author": "조은아" if i % 2 == 1 else "민수",
        "tags": ["파이썬", "Flask"] if i % 3 != 0 else ["MongoDB"],
        "comments": [],
        "created_at": "2026-12-11",
    })

# TODO 3. 여러 번 실행해도 중복으로 쌓이지 않게 하기
posts.delete_many({})

# TODO 4. 저장하고, 몇 개 들어갔는지 출력하기
posts.insert_many(seed_posts)
print(posts.count_documents({}))
