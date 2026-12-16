# Day 5 테스트 질문과 실행 결과

- 실행일: 2026-12-15, 서버를 실제로 띄우고 `POST /api/agent/run`에 요청을 보낸 결과입니다.
- 게시판 원본(`daba`)은 건드리지 않고, 글 30개를 복사한 `daba_test` DB를 썼습니다 (`DB_NAME=daba_test`).
- 댓글 요약과 운영자 보조 확인용으로 'venv는 왜 만드나요?' 글에 테스트 댓글 5개(다툼 1개, 광고 1개 포함)를 `daba_test`에만 넣었습니다.
- AI 답변 문장은 실행할 때마다 조금씩 달라질 수 있습니다.

| 번호 | 내용 | 예상 결과 | 결과 | 사용한 tool |
|---|---|---|---|---|
| Q1 | 질문 답변 | qa 분류, venv 글을 근거로 답하고 출처 표시 | 통과 | rag_ask |
| Q2 | 중복 글 확인 | duplicate 분류, 'chunk로는 왜 나누나요?' 글을 중복으로 안내 | 통과 (유사도 0.802, 높음) | detect_duplicate |
| Q3 | 글쓰기 점검(버튼과 같은 요청) | 도구 4개 실행, 중복 '낮음', 제목·태그·초안 제안 | 통과. 단, 관련 글 목록에 상관없는 글(MongoDB, .gitignore 등)이 섞임 | search_posts → detect_duplicate → suggest_tags → improve_draft |
| Q4 | 댓글 요약 | summary 분류, 글을 찾아 댓글 5개 요약 | 통과 | search_posts → get_post → summarize_comments |
| Q5 | 주간 리포트 | report 분류, 이번 주 태그 빈도 정리 | 통과 | list_recent_posts |
| Q6 | 운영자 보조 | moderate 분류, 비난 댓글과 광고 댓글만 골라냄 | 통과 (2건, 평범한 댓글은 제외) | find_controversial |
| Q7 | 도구 실패 | 잘못된 ID라 실패, 이유가 답변에 포함 | 통과 | get_post |
| Q8 | 근거 없는 질문 | 게시판에 없는 내용이라 '근거 부족' | 통과 | rag_ask |
| Q9 | 빈 요청 | 400 오류 | 통과 | - |

## 실제 요청과 응답

### Q1 질문 답변 (HTTP 200, 6.0초)

요청
```json
{"message": "venv는 왜 만드나요?"}
```
응답
```json
{
  "answer": "프로젝트마다 라이브러리 버전이 섞이지 않게 하려고 써요.",
  "data": {
    "sources": [
      {
        "id": "6b1f45c0a5940a6223c563fe",
        "score": 0.808,
        "title": "venv는 왜 만드나요?"
      }
    ]
  },
  "run_id": "6b2093bcfb77b2a3143e703e",
  "tools_used": [
    "rag_ask"
  ],
  "type": "qa"
}
```

### Q2 중복 글 확인 (HTTP 200, 9.4초)

요청
```json
{"message": "이 글이랑 비슷한 글이 이미 있는지 확인해 줘", "title": "chunk로 왜 쪼개서 저장해요?", "body": "긴 글을 그냥 통째로 저장하면 안 되고 조각으로 나누는 이유가 궁금해요."}
```
응답
```json
{
  "answer": "비슷한 내용의 글이 이미 있습니다. \n\n가장 유사한 글은 chunk로는 왜 나누나요? 입니다.\n\n새 글을 작성하기보다 기존 글에 댓글을 남기는 것을 추천합니다.",
  "data": {
    "duplicate": {
      "advice": "새 글보다 기존 글에 댓글을 다는 것을 추천해요.",
      "level": "높음",
      "posts": [
        {
          "id": "6b1f45c0a5940a6223c56411",
          "score": 0.802,
          "title": "chunk로는 왜 나누나요?"
        },
        {
          "id": "6b1f45c0a5940a6223c56412",
          "score": 0.653,
          "title": "embedding은 뭔가요?"
        },
        {
          "id": "6b1f45c0a5940a6223c56403",
          "score": 0.652,
          "title": "GET과 POST는 언제 쓰나요?"
        }
      ]
    }
  },
  "run_id": "6b2093c8fb77b2a3143e703f",
  "tools_used": [
    "detect_duplicate"
  ],
  "type": "duplicate"
}
```

### Q3 글쓰기 점검(버튼과 같은 요청) (HTTP 200, 8.3초)

요청
```json
{"type": "write", "title": "도커 질문", "body": "도커 컨테이너에서 Flask 서버를 켰는데 브라우저에서 접속이 안 돼요. 포트는 -p 5000:5000 으로 열었어요."}
```
응답
```json
{
  "answer": "중복 게시글 우려가 낮아 새 글을 작성해도 좋습니다. 추천 태그는 Flask이며, 글 제목은 도커 컨테이너 Flask 서버 접속 불가 문제로 수정해 작성해 보세요.",
  "data": {
    "draft": {
      "draft": "도커 컨테이너에서 Flask 서버를 켰는데 브라우저에서 접속이 안 돼요. 포트는 -p 5000:5000 으로 열었어요. (여기에 추가적인 오류 메시지나 설정을 적어 주세요)",
      "outline": [
        "도커 컨테이너에서 Flask 서버 실행 상황",
        "포트 포워딩 설정 확인 (-p 5000:5000)",
        "브라우저 접속 불가 문제 발생"
      ],
      "title": "도커 컨테이너 Flask 서버 접속 불가 문제"
    },
    "duplicate": {
      "advice": "새 글을 작성해도 좋아요.",
      "level": "낮음",
      "posts": [
        {
          "id": "6b1f45c0a5940a6223c563fd",
          "score": 0.746,
          "title": "Flask 서버는 어떻게 켜나요?"
        },
        {
          "id": "6b1f45c0a5940a6223c56419",
          "score": 0.7,
          "title": "서버를 고쳤는데 화면이 그대로예요"
        },
        {
          "id": "6b1f45c0a5940a6223c5640b",
          "score": 0.684,
          "title": "CORS 에러는 왜 나나요?"
        }
      ]
    },
    "related": [
      {
        "id": "6b1f45c0a5940a6223c5641a",
        "score": 0.679,
        "title": "MongoDB 연결이 안 돼요"
      },
      {
        "id": "6b1f45c0a5940a6223c563fd",
        "score": 0.677,
        "title": "Flask 서버는 어떻게 켜나요?"
      },
      {
        "id": "6b1f45c0a5940a6223c563fe",
        "score": 0.664,
        "title": "venv는 왜 만드나요?"
      },
      {
        "id": "6b1f45c0a5940a6223c56419",
        "score": 0.662,
        "title": "서버를 고쳤는데 화면이 그대로예요"
      },
      {
        "id": "6b1f45c0a5940a6223c5640d",
        "score": 0.661,
        "title": ".gitignore는 왜 필요한가요?"
      }
    ],
    "tags": [
      "Flask"
    ]
  },
  "run_id": "6b2093d3fb77b2a3143e7040",
  "tools_used": [
    "search_posts",
    "detect_duplicate",
    "suggest_tags",
    "improve_draft"
  ],
  "type": "write"
}
```

### Q4 댓글 요약 (HTTP 200, 13.3초)

요청
```json
{"message": "venv는 왜 만드는지 쓴 글의 댓글 요약해 줘"}
```
응답
```json
{
  "answer": "댓글 요약 내용입니다.\n\nvenv가 필요 없다는 의견과 버전 충돌 방지를 위해 필수적이라는 의견이 대립했습니다. 이 과정에서 감정적인 언쟁이 있었고, 과외 홍보 댓글도 달렸습니다.",
  "data": {
    "related": [
      {
        "id": "6b1f45c0a5940a6223c563fe",
        "score": 0.826,
        "title": "venv는 왜 만드나요?"
      }
    ]
  },
  "run_id": "6b2093e4fb77b2a3143e7041",
  "tools_used": [
    "search_posts",
    "get_post",
    "summarize_comments"
  ],
  "type": "summary"
}
```

### Q5 주간 리포트 (HTTP 200, 3.4초)

요청
```json
{"message": "이번 주에 게시판에서 많이 나온 주제 정리해 줘"}
```
응답
```json
{
  "answer": "이번 주 게시판 주간 리포트입니다.\n\n총 30개의 게시글이 올라왔으며, 태그별 주요 주제는 다음과 같습니다.\n\nAI (8건): RAG, MCP, 에이전트, Gemini 등 인공지능 관련 질문이 가장 많았습니다.\nFlask (6건): 서버 실행, jsonify, 주소 설정, CORS 등 플라스크 활용법이 다뤄졌습니다.\nMongoDB (4건): ObjectId, insert, find 등 데이터베이스 관련 질문이 있었습니다.\n자바스크립트 (4건): fetch, async/await, querySelector 등 프론트엔드 기초 질문이 나왔습니다.\nRAG (4건): 청크, 임베딩, top-k 등 AI 검색 증강 생성 관련 주제가 공유되었습니다.\n파이썬 / HTTP / 보안 / git (각 3건): venv, GET/POST, CORS, 보안 설정, 깃 사용법 등이 논의되었습니다.",
  "data": {
    "topics": [
      {
        "count": 8,
        "tag": "AI"
      },
      {
        "count": 6,
        "tag": "Flask"
      },
      {
        "count": 4,
        "tag": "MongoDB"
      },
      {
        "count": 4,
        "tag": "자바스크립트"
      },
      {
        "count": 4,
        "tag": "RAG"
      },
      {
        "count": 3,
        "tag": "파이썬"
      },
      {
        "count": 3,
        "tag": "HTTP"
      },
      {
        "count": 3,
        "tag": "보안"
      },
      {
        "count": 3,
        "tag": "git"
      },
      {
        "count": 1,
        "tag": "venv"
      }
    ]
  },
  "run_id": "6b2093eafb77b2a3143e7042",
  "tools_used": [
    "list_recent_posts"
  ],
  "type": "report"
}
```

### Q6 운영자 보조 (HTTP 200, 9.7초)

요청
```json
{"message": "운영자가 확인해야 할 댓글 찾아 줘"}
```
응답
```json
{
  "answer": "운영자가 확인해야 할 댓글은 총 2개입니다.\n\n1. 게시글: venv는 왜 만드나요?\n작성자: 민수\n내용: 그건 관리를 못해서죠. 그것도 모르면서 아는 척 좀 하지 마세요.\n사유: 상대방을 비난하고 공격적인 태도를 보이고 있습니다.\n\n2. 게시글: venv는 왜 만드나요?\n작성자: 철수\n내용: 싸게 과외해 드립니다. 010-0000-0000 으로 연락 주세요.\n사유: 개인정보가 포함된 광고성 댓글입니다.",
  "data": {
    "flagged": [
      {
        "author": "민수",
        "comment": "그건 관리를 못해서죠. 그것도 모르면서 아는 척 좀 하지 마세요.",
        "no": 6,
        "post_id": "6b1f45c0a5940a6223c563fe",
        "reason": "상대방을 비난하고 공격적인 태도를 보이고 있습니다.",
        "title": "venv는 왜 만드나요?"
      },
      {
        "author": "철수",
        "comment": "싸게 과외해 드립니다. 010-0000-0000 으로 연락 주세요.",
        "no": 8,
        "post_id": "6b1f45c0a5940a6223c563fe",
        "reason": "개인정보(전화번호)가 포함된 광고성 댓글입니다.",
        "title": "venv는 왜 만드나요?"
      }
    ]
  },
  "run_id": "6b2093f7fb77b2a3143e7043",
  "tools_used": [
    "find_controversial"
  ],
  "type": "moderate"
}
```

### Q7 도구 실패 (HTTP 200, 0.0초)

요청
```json
{"type": "summary", "post_id": "1234"}
```
응답
```json
{
  "answer": "요청한 작업을 끝내지 못했어요.\n\n[실패한 작업]\n- get_post: 잘못된 게시글 ID예요.",
  "data": {},
  "run_id": "6b2093fafb77b2a3143e7044",
  "tools_used": [
    "get_post"
  ],
  "type": "summary"
}
```

### Q8 근거 없는 질문 (HTTP 200, 2.2초)

요청
```json
{"message": "오늘 점심 메뉴 추천해 줄래?"}
```
응답
```json
{
  "answer": "게시판에 근거가 부족해서 답할 수 없어요.",
  "data": {
    "sources": []
  },
  "run_id": "6b2093fffb77b2a3143e7045",
  "tools_used": [
    "rag_ask"
  ],
  "type": "qa"
}
```

### Q9 빈 요청 (HTTP 400, 0.0초)

요청
```json
{}
```
응답
```json
{
  "error": "message, post_id, 또는 title과 body가 필요해요."
}
```

## 화면에서 확인한 것

- `/write`: 'AI 점검' → 중복 가능성, 관련 글, 개선 제목, 본문 구조, 초안, 추천 태그, 사용한 도구가 표시됨
- `/write`: '반영' 버튼으로 제목·본문·태그를 넣고 저장 → 목록에 새 글이 생김
- `/posts/<id>`: 'AI 요약' → 댓글 요약과 사용한 도구(get_post → summarize_comments)가 표시됨
- 브라우저 콘솔 오류 없음

## 그 밖의 확인

- `python test_agent.py`: 같은 호출 반복 방지, 최대 5번 제한, 도구 에러 처리, 낱말 규칙 분류 통과 (Gemini를 부르지 않음)
- `python test_mcp.py`: MCP 도구 3개가 전과 같이 동작
- 실행 로그: `agent_runs` 컬렉션에 요청, 분류, 도구 실행, 결과, 최종 답변이 저장됨

## 중복 기준을 고친 이유

처음 기준(0.85 이상이면 '높음')에서는 제목이 똑같은 글도 0.826이라 '보통'으로 나왔습니다. 실제 점수를 보고 0.80으로 낮췄습니다. 글 30개로 몇 번 재 본 값이라 정확한 기준은 아닙니다.
