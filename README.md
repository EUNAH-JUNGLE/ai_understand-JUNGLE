# AI 게시판 도우미

작은 게시판에 RAG, MCP, Agent를 붙이는 정글 과제입니다.

- 날짜별 할 일: [docs/PLAN.md](docs/PLAN.md)
- AI 사용 수준: Day 1~4는 학습 보조 (개념 학습, 코드 이해, 힌트, 코드 리뷰, 오류 분석)로 직접 구현. Day 5 코드는 허락을 받고 AI가 작성.

## 사용 기술
- 서버: Python, Flask
- DB: MongoDB (pymongo), 데이터베이스 `daba`
- 화면: HTML, CSS, JavaScript (Jinja 템플릿, `fetch`로 API 호출)
- AI: Gemini API (`google-genai`)
  - embedding 모델 `gemini-embedding-001`
  - 답변 모델 `gemini-3.5-flash-lite`

## 실행 방법과 환경 변수

1. 가상환경을 만들고 켭니다.
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
2. 라이브러리를 설치합니다. (`requirements.txt`에 적은 목록 기준)
   ```
   pip install -r requirements.txt
   ```
3. MongoDB를 켭니다. (`localhost:27017`)
4. `.env.example`을 복사해 `.env`를 만들고 키를 채웁니다. `.env`는 `.gitignore`에 들어 있어서 깃허브에 올라가지 않습니다.
   ```
   GEMINI_API_KEY=여기에_본인_키
   ```
5. 연습용 글 30개를 넣습니다. (실행하면 기존 글을 지우고 다시 넣습니다)
   ```
   python seed.py
   ```
6. (선택) 글을 미리 embedding 해 둡니다. 안 해도 질문할 때 자동으로 만듭니다.
   ```
   python rag.py
   ```
7. 서버를 켭니다.
   ```
   python app.py
   ```
   브라우저에서 http://127.0.0.1:5000 으로 접속합니다.

보조 스크립트: `test_gemini.py` (Gemini 연결 확인), `make_chunks.py` (게시글이 chunk로 어떻게 나뉘는지 출력), `test_mcp.py` (MCP tool 요청과 응답 확인), `test_agent.py` (Agent 안전장치 확인, Gemini·DB 없이 실행)

| 환경 변수 | 설명 |
|---|---|
| `GEMINI_API_KEY` | Gemini API 키. 코드나 README에 직접 적지 않습니다. |
| `DB_NAME` | (선택) 데이터베이스 이름. 안 정하면 `daba`. 테스트할 때 다른 DB를 쓰려고 만들었습니다. |

## 웹 화면 설명

| 주소 | 화면 |
|---|---|
| `/` | 게시글 목록 (제목, 작성자, 태그, 작성일) |
| `/posts/<id>` | 게시글 상세. 본문, 태그, 댓글 목록과 댓글 작성 |
| `/write` | 게시글 작성 (제목, 본문, 작성자, 태그). |
| `/ask` | AI 도우미. 질문을 입력하면 답과 참고한 게시글(출처)을 보여 줍니다. |

## API 목록

| 메서드 | 주소 | 설명 |
|---|---|---|
| GET | `/api/posts` | 게시글 목록 (본문과 댓글은 제외) |
| GET | `/api/posts/<id>` | 게시글 상세 (본문, 댓글 포함). 없는 id는 404, 잘못된 id는 400 |
| POST | `/api/posts` | 게시글 작성. 제목, 본문, 작성자가 비면 400 |
| POST | `/api/posts/<id>/comments` | 댓글 작성. 작성자, 내용이 비면 400, 없는 글은 404 |
| POST | `/api/rag/ask` | 게시글을 근거로 질문에 답하기 |
| POST | `/api/agent/run` | Agent 실행 (아래 'Agent 처리 흐름') |

`POST /api/posts` 요청 예시 (태그는 쉼표로 구분한 글자)
```json
{ "title": "제목", "body": "본문", "author": "조은아", "tags": "Flask, git" }
```

`POST /api/rag/ask`
```json
// 요청 (1~500자)
{ "question": "chunk는 왜 나누나요?" }

// 응답
{
  "answer": "...",
  "enough": true,
  "sources": [{ "id": "게시글 id", "title": "게시글 제목", "score": 0.81 }]
}
```
질문이 비었거나 500자를 넘으면 400, Gemini 호출이 실패하면 502를 돌려줍니다.

## 데이터 구조

`daba.posts` (게시글) 한 건의 모양입니다.
```json
{
  "_id": "ObjectId",
  "title": "제목",
  "body": "본문",
  "author": "작성자",
  "tags": ["Flask", "git"],
  "comments": [
    { "author": "민수", "body": "댓글 내용", "created_at": "2026-12-14" }
  ],
  "created_at": "2026-12-14"
}
```

`daba.chunks` (RAG용 조각) 한 건의 모양입니다.
```json
{
  "post_id": "게시글 id (문자열)",
  "title": "게시글 제목",
  "order": 0,
  "text": "chunk 글자",
  "vector": [0.01, -0.02, "..."]
}
```

## RAG 구현 방식

흐름: 게시글 → chunk → embedding 저장 → 질문과 비슷한 chunk 찾기 → LLM이 답하기

1. **문서 만들기** (`make_chunks.py`): 제목, 본문, 태그, 댓글을 빈 줄로 나눠 한 글로 합칩니다.
2. **chunk 나누기** (`split_chunks`): 한 조각은 최대 200자입니다.
   1. 빈 줄로 **문단**을 나눕니다. 크기 안에 들어가는 문단은 그대로 둡니다.
   2. 큰 문단은 `. ? !` 뒤의 공백에서 **문장**으로 나눕니다.
   3. 작은 덩어리를 **크기**를 넘지 않게 이어 붙입니다.
   4. 한 문장이 너무 길면 **글자 수**로 더 자릅니다.
   5. **overlap**: 두 번째 조각부터 앞 조각의 끝 50자를 앞에 붙입니다. 경계에서 맥락이 끊기지 않게 하려는 것입니다.
3. **embedding 저장** (`rag.py`의 `sync_index`): chunk를 `gemini-embedding-001`로 숫자 목록으로 바꿔 `chunks` 컬렉션에 저장합니다. 글이 새로 생기거나 바뀌면(댓글 추가 포함) 그 글만 다시 만들고, 지워진 글의 chunk는 지웁니다. 질문이 올 때마다 먼저 실행됩니다.
4. **top-k 검색** (`search`): 질문도 embedding으로 바꾸고, 코사인 유사도로 가장 비슷한 chunk 3개(`TOP_K`)를 고릅니다.
5. **근거 부족 판단**: 유사도가 0.67(`MIN_SCORE`) 미만이면 관련 없는 글로 보고 LLM을 부르지 않은 채 "게시판에 근거가 부족해서 답할 수 없어요."라고 답합니다. (`enough: false`)
6. **답변 만들기** (`ask`): 고른 chunk를 프롬프트에 넣고, 그 내용만 근거로 답하게 합니다. 글 안에 시키는 말이 있어도 따르지 않도록 지시합니다. LLM이 근거 부족이라고 답해도 같은 처리를 합니다.
7. **출처 표시**: 같은 글의 chunk가 여러 개여도 글 하나로 합쳐 id, 제목, 유사도를 `sources`로 돌려줍니다.

## MCP tool 목록

MCP 서버(`mcp_server.py`)는 stdio 방식으로 도구 3개를 엽니다. 실제 기능은 `tools.py`에 있습니다.

| tool | 입력 | 하는 일 | 성공 응답 |
|---|---|---|---|
| `search_posts` | `query` (1~200자), `limit` (1~10, 기본 5) | 검색어와 뜻이 비슷한 게시글 찾기 (유사도 0.65 이상) | `{"ok": true, "results": [{"id", "title", "score"}]}` |
| `get_post` | `post_id` | 게시글의 본문, 태그, 댓글까지 가져오기 | `{"ok": true, "post": {...}}` |
| `suggest_tags` | `title` (1~200자), `body` (1~5000자) | Gemini가 태그를 최대 5개 추천 (저장하지 않음) | `{"ok": true, "tags": [...]}` |

- **입력값 검증**: 위 범위를 벗어나거나 게시글 ID가 잘못되면 거절합니다.
- **오류 응답**: 모든 오류는 `{"ok": false, "error": "이유"}` 모양입니다. 타입이 틀리거나 인자가 빠진 요청도 같습니다.
- **호출 로그**: `logs/tool_calls.log`에 도구 이름, 입력값, 성공 여부, 오류를 남깁니다. (깃허브에는 올리지 않습니다)

테스트 (MongoDB와 `.env`의 키가 필요합니다. MCP 서버는 스크립트가 알아서 켭니다)
```
python test_mcp.py
```

## Agent 처리 흐름

코드는 `agent.py`에 있습니다. 도구는 MCP와 같은 `search_posts`, `get_post`, `suggest_tags` 3개만 씁니다.

1. **요청 받기**: `POST /api/agent/run`에 `message`(요청 문장, 500자)나 `title`+`body`(글 초안)나 `post_id`를 보냅니다. 버튼은 `mode`도 함께 보냅니다.
2. **종류 고르기**: `mode`가 있으면 그대로, 없으면 낱말 규칙으로 고릅니다. 규칙으로 하나로 정해지지 않는 애매한 요청만 Gemini가 고릅니다.
3. **도구 실행**: `search_posts`(id·제목·점수만)로 관련 글을 찾고 → 상위 글의 `get_post`(제목·본문·댓글·태그 전체)로 본문을 읽습니다. 글쓰기 보조와 점검은 마지막에 `suggest_tags`도 부릅니다.
4. **반복 제한**: 도구는 최대 5번, 본문을 읽는 글은 최대 3개, 같은 도구+같은 인자는 한 번만 부릅니다.
5. **최종 답변**: 읽은 글만 근거로 Gemini가 답과 출처 글 id를 씁니다. 읽지 않은 글을 출처로 적으면 인정하지 않습니다.
6. **근거 부족**: 글을 못 찾았거나 실패했거나 출처가 없으면 "게시판에 근거가 부족해서 답할 수 없어요." 아래에 `이유:` 한 줄을 붙입니다.
7. **로그**: 요청, 모드, 도구 호출 목록, 답변, 출처를 `daba.agent_logs`에 저장하고 같은 도구 호출 목록을 응답에도 넣습니다.

| 종류 (`mode`) | 화면 | 도구 순서 |
|---|---|---|
| 질문 답변 (`qa`) | (요청 문장으로 직접 호출) | `search_posts` → `get_post`×3 |
| 중복 글 확인 (`duplicate`) | (요청 문장으로 직접 호출) | `search_posts` → `get_post`×3 |
| 글쓰기 보조 (`write`) | 작성 화면 'AI로 점검' | `search_posts` → `get_post`×3 → `suggest_tags` |
| AI 요약 (`summary`) | 상세 화면 'AI 요약'(`post_id`), 목록 화면 'AI 요약'(주제) | (`search_posts` →) `get_post` |
| AI 점검 (`check`) | 목록 화면 'AI 점검' | `search_posts` → `get_post`×3 → `suggest_tags` |

중복 가능성(높음/보통/낮음)은 AI가 아니라 검색 점수로 코드가 정합니다. 비슷한 글이 없으면 중복 확인과 글쓰기 보조는 "근거 부족"이 아니라 "중복 낮음"으로 답합니다.

화면: 목록 화면 위의 입력칸에 주제를 쓰고 'AI 점검' 또는 'AI 요약'을 누르면 아래 패널에 답, 출처 글(제목을 누르면 상세 화면), 사용한 도구가 나옵니다.

응답 모양
```json
{ "run_id": "...", "mode": "write", "mode_name": "글쓰기 보조", "chosen_by": "button", "answer": "...",
  "enough": true, "sources": [{ "id": "...", "title": "..." }],
  "data": { "level": "높음", "advice": "...", "related": [{ "id": "...", "title": "...", "score": 0.9 }], "title": "개선된 제목", "tags": ["..."] },
  "tool_calls": [{ "tool": "search_posts", "args": { }, "ok": true, "error": null, "seconds": 0.8 }] }
```

## 통합 시나리오 실행 결과

글 초안 입력 → 'AI 점검' → 제안 확인 → '반영' → 저장을 화면에서 실행했습니다.

1. 제목 "도커 질문", 본문에 컨테이너의 Flask 접속 문제를 입력
2. 'AI 점검': `search_posts` → `detect_duplicate` → `suggest_tags` → `improve_draft` 실행
3. 중복 가능성 "낮음", 추천 태그 `Flask`, 개선 제목 "도커 컨테이너 Flask 서버 브라우저 접속 불가 문제" 표시
4. '반영' 후 저장 → 목록에 새 글이 추가됨

다듬은 초안에는 모르는 부분이 "(여기에 ~을 적어 주세요)"로 남으니 저장 전에 고쳐야 합니다.

## 테스트 질문 5개와 결과

전체 요청과 응답은 [docs/TEST_RESULTS.md](docs/TEST_RESULTS.md)에 있습니다.

| 번호 | 요청 | 결과 |
|---|---|---|
| 1 | "venv는 왜 만드나요?" | 질문 답변, 출처 글 표시. 통과 |
| 2 | chunk 관련 초안 + "비슷한 글이 있는지 확인해 줘" | 중복 "높음", 기존 글 안내. 통과 |
| 3 | 도커 질문 초안 (AI 점검) | 도구 4개 실행, 제목·태그·초안 제안. 통과 (관련 글에 상관없는 글이 섞임) |
| 4 | "venv는 왜 만드는지 쓴 글의 댓글 요약해 줘" | 댓글 5개 요약. 통과 |
| 5 | "이번 주에 게시판에서 많이 나온 주제 정리해 줘" | AI 8건, Flask 6건 등. 통과 |

추가로 운영자 보조, 도구 실패, 근거 없는 질문, 빈 요청도 확인했습니다.

## 구현하며 배운 점

(직접 채우기)

## 한계점과 개선 아이디어

- Agent의 도구 순서는 코드에 정해 둔 규칙입니다. LLM이 스스로 도구를 고르는 방식(function calling)은 아닙니다.
- 중복 기준(0.80, 0.75)은 글 30개로 몇 번 재 본 값입니다.
- 관련 글 검색 기준(0.65)이 느슨해 상관없는 글이 섞입니다.
- 운영자 보조는 최근 댓글 100개까지만 보고, AI 판단이라 놓치거나 잘못 고를 수 있습니다.
- 주간 리포트의 주제는 태그 빈도로 셉니다.
- 로그인이 없어 누구나 운영자 보조를 부를 수 있고, AI 호출 횟수 제한도 없습니다.
- 댓글과 게시글이 Gemini에게 전달됩니다. 개인정보가 있으면 함께 전달됩니다.
