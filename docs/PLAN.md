# 날짜별 할 일

하루 목표의 "끝 확인"을 통과하면 다음 Day로 넘어갑니다.

## Day 1 - 게시판 기본 (지금)
- [ ] Flask 서버 켜기 (`app.py`)
- [ ] MongoDB 연결 (`db.py`)
- [ ] 게시글 목록 / 상세 / 작성 / 댓글 API (`app.py`)
- [ ] seed data 30개 이상, 주제는 정글 Q&A (`seed.py`)
- [ ] 목록, 상세, 작성 화면 (`templates/`, `static/`)
- 끝 확인: 브라우저에서 글을 쓰고, 목록에서 보고, 상세에서 댓글을 달 수 있다

## Day 2 - LLM 연결과 RAG 준비
- [ ] Gemini API 키를 `.env`에 넣고 질문 한 번 보내 보기
- [ ] 게시글(제목, 본문, 태그, 댓글)을 RAG 문서로 바꾸기
- [ ] 긴 본문을 chunk로 나누기
- 끝 확인: LLM 답이 출력되고, 게시글 하나가 chunk 여러 개로 나온다

## Day 3 - RAG 질의응답
- [ ] chunk마다 embedding 만들기
- [ ] 질문과 비슷한 chunk top-k 찾기
- [ ] `POST /api/rag/ask` 와 AI 도우미 화면
- [ ] 참고 게시글 ID와 제목 표시, 근거가 부족하면 부족하다고 답하기
- 끝 확인: 질문하면 출처가 있는 답이 나온다

## Day 4 - MCP tool 3개
- [ ] `search_posts`, `get_post`, `suggest_tags`
- [ ] 입력값 검증, 오류 응답, 호출 로그
- 끝 확인: 테스트 script로 tool 요청과 응답을 볼 수 있다

## Day 5 - Agent와 통합 시나리오
- [x] 요청 유형 분류 (4가지 이상)
- [x] tool 선택과 실행, 최대 반복 횟수, 같은 tool 반복 방지
- [x] 실패 이유 반영, 사용한 tool 목록, 실행 로그 저장
- [x] `POST /api/agent/run` 과 "AI로 점검" 버튼
- [x] 게시글 상세의 AI 요약 버튼
- [x] 테스트 질문 5개 실행, README 정리
- 끝 확인: 글 초안 입력 -> AI로 점검 -> 제안 확인 -> 저장이 된다
