import re

from db import posts          # db.py에서 만든 posts 컬렉션 가져오기

CHUNK_SIZE = 200              # 한 조각의 최대 글자 수
OVERLAP = 50                  # 앞 조각의 끝부분을 다음 조각 앞에 붙이는 글자 수


def post_to_document(post):
    """게시글 하나를 긴 글(문서)로 합친다. 제목, 본문, 태그, 댓글은 빈 줄로 나눠 각각 문단이 되게 한다."""
    parts = [f"제목: {post['title']}", post["body"]]
    if post.get("tags"):                     # 태그가 있으면 "태그: Flask, git" 추가
        parts.append(f"태그: {', '.join(post['tags'])}")
    for c in post.get("comments", []):       # 댓글이 없는 글도 에러 안 나게 .get 사용
        parts.append(f"댓글: {c['body']}")
    return "\n\n".join(parts)


def split_units(text, limit):
    """1) 문단 -> 2) 문장 -> 3) 그래도 크면 글자 수로 나눠서, limit 이하의 작은 덩어리 목록을 만든다.
    덩어리마다 (앞에 붙일 구분 글자, 내용) 모양이다."""
    units = []
    text = text.replace("\r\n", "\n")
    # 1) 문단 구분: 빈 줄
    for paragraph in re.split(r"\n\s*\n", text):         
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        if len(paragraph) <= limit:                       # 문단이 통째로 들어가면 안 자른다
            units.append(("\n\n", paragraph))
            continue

        # 2) 문장 구분: . ? ! 뒤에 공백이 있을 때만 
        for n, sentence in enumerate(re.split(r"(?<=[.?!])\s+", paragraph)):
            sep = "\n\n" if n == 0 else " "
            for start in range(0, len(sentence), limit):  

                # 3) 한 문장이 너무 길면 글자 수로 분할
                units.append((sep, sentence[start:start + limit]))
                sep = ""
    return units


def split_chunks(text):
    """작은 덩어리를 크기 안에서 최대한 이어 붙이고, 마지막에 overlap을 붙인다."""
    limit = CHUNK_SIZE - OVERLAP - 1                      # overlap(+줄바꿈) 자리를 미리 비워 두기
    chunks = []
    current = ""
    for sep, unit in split_units(text, limit):
        if not current:
            current = unit
        elif len(current) + len(sep) + len(unit) <= limit:   # 4) Chunk Size 확인
            current += sep + unit
        else:                                             # 넘치면 지금 조각을 마감하고 새로 시작
            chunks.append(current)
            current = unit
    if current:
        chunks.append(current)

    # 5) Overlap: 두 번째 조각부터 앞 조각의 끝 OVERLAP 글자를 앞에 붙인다
    return chunks[:1] + [prev[-OVERLAP:] + "\n" + cur for prev, cur in zip(chunks, chunks[1:])]


if __name__ == "__main__":   # 직접 실행할 때만 출력 (rag.py가 함수를 가져갈 때는 안 돌게)
    for post in posts.find():
        doc = post_to_document(post)
        chunks = split_chunks(doc)
        print(f"=== {post['title']} (글자 {len(doc)}개, chunk {len(chunks)}개) ===")
        for i, chunk in enumerate(chunks):
            print(f"[chunk {i}] {chunk}")
            print("-" * 20)

    # 긴 글이 어떻게 나뉘는지 확인용: 문단 2개, 문장 여러 개
    test = "\n\n".join([
        " ".join(f"첫 번째 문단의 {n}번 문장입니다." for n in range(1, 11)),
        " ".join(f"두 번째 문단의 {n}번 문장인가요?" for n in range(1, 11)),
    ])
    print(f"=== 테스트 글 (글자 {len(test)}개) ===")
    for i, c in enumerate(split_chunks(test)):
        print(f"[chunk {i}] ({len(c)}자)")
        print(c)
        print("-" * 20)
