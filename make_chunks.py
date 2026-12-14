from db import posts          # db.py에서 만든 posts 컬렉션 가져오기

CHUNK_SIZE = 200              # 한 조각의 글자 수
OVERLAP = 50                  # 앞 조각과 겹치는 글자 수 (문장이 잘려도 맥락이 이어지게)


def post_to_document(post):
    """게시글 하나를 하나의 긴 글(문서)로 합친다."""
    text = f"제목: {post['title']}\n{post['body']}"
    if post.get("tags"):                     # 태그가 있으면 "태그: Flask, git" 한 줄 추가
        text += f"\n태그: {', '.join(post['tags'])}"
    for c in post.get("comments", []):       # 댓글이 없는 글도 에러 안 나게 .get 사용
        text += f"\n댓글: {c['body']}"
    return text


def split_chunks(text):
    """긴 글을 CHUNK_SIZE 글자씩 자르되, OVERLAP만큼 겹치게 한다."""
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + CHUNK_SIZE])
        start += CHUNK_SIZE - OVERLAP        # 150글자씩 앞으로 이동
    return chunks


if __name__ == "__main__":   # 직접 실행할 때만 출력 (rag.py가 함수를 가져갈 때는 안 돌게)
    for post in posts.find():
        doc = post_to_document(post)
        chunks = split_chunks(doc)
        print(f"=== {post['title']} (글자 {len(doc)}개, chunk {len(chunks)}개) ===")
        for i, chunk in enumerate(chunks):
            print(f"[chunk {i}] {chunk}")
            print("-" * 20)

    test = "가나다라마바사아자차" * 50          # 500글자짜리 가짜 글
    for i, c in enumerate(split_chunks(test)):
        print(i, len(c), c[:15])
