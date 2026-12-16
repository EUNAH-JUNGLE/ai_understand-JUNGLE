# Day 5 - Agent의 안전장치 테스트 (Gemini와 MongoDB를 부르지 않는다). 실행: python test_agent.py
import agent
from rag import NOT_ENOUGH


def ok_tool(**args):
    return {"ok": True}


def broken_tool(**args):
    raise RuntimeError("일부러 낸 에러")


# 1) 같은 도구를 같은 인자로 계속 고르면 한 번만 실행하고 멈춘다
steps, stopped = agent.run_steps("summary", {}, planner=lambda *a: ("ok", {}), toolbox={"ok": ok_tool})
assert (len(steps), stopped) == (1, "repeated_call")
print("같은 호출 반복 방지: 실행", len(steps), "번, 멈춘 이유", stopped)

# 2) 매번 다른 인자로 계속 고르면 최대 5번에서 멈춘다
planner = lambda mode, request, steps, count=iter(range(100)): ("ok", {"n": next(count)})
steps, stopped = agent.run_steps("summary", {}, planner=planner, toolbox={"ok": ok_tool})
assert (len(steps), stopped) == (5, "max_steps") and agent.MAX_STEPS == 5
print("최대 반복 제한: 실행", len(steps), "번, 멈춘 이유", stopped)

# 3) 도구가 에러를 내도 죽지 않는다
planner = lambda mode, request, steps: None if steps else ("broken", {})
steps, stopped = agent.run_steps("summary", {}, planner=planner, toolbox={"broken": broken_tool})
assert not steps[0]["ok"] and "일부러 낸 에러" in steps[0]["error"]
print("도구 실패 처리:", steps[0]["error"])

# 4) 가짜 도구로 종류별 도구 순서 확인 (search 1 + get_post 3 + suggest_tags 1 = 최대 5번)
posts = {str(n): {"id": str(n), "title": f"글{n}", "body": "본문", "tags": ["a"],
                  "comments": [{"author": "x", "body": "댓글"}]} for n in range(5)}
fake = {
    "search_posts": lambda query, limit: {"ok": True, "results": [
        {"id": str(n), "title": f"글{n}", "score": 0.9 - n * 0.05} for n in range(5)]},   # 5개를 찾아도 3개만 읽는다
    "get_post": lambda post_id: {"ok": True, "post": posts[post_id]},
    "suggest_tags": lambda title, body: {"ok": True, "tags": ["b"]},
}
draft = {"message": "이 질문 올려도 될까?", "title": "제목", "body": "본문"}
orders = {}
for mode, request in [("qa", {"message": "질문"}), ("duplicate", draft), ("write", draft),
                      ("summary", {"message": "주제"}), ("check", {"message": "주제"}),
                      ("summary", {"message": "이 글 요약", "post_id": "1"})]:
    steps, stopped = agent.run_steps(mode, request, toolbox=fake)
    orders[mode + ("(글 하나)" if request.get("post_id") else "")] = [s["tool"] for s in steps]
    assert stopped == "done" and len(steps) <= agent.MAX_STEPS
S, G, T = "search_posts", "get_post", "suggest_tags"
assert orders["qa"] == orders["duplicate"] == orders["summary"] == [S, G, G, G]
assert orders["write"] == orders["check"] == [S, G, G, G, T]
assert orders["summary(글 하나)"] == [G]               # post_id를 주면 검색 없이 그 글만 읽는다
for mode, order in orders.items():
    print("도구 순서", mode, "=", " -> ".join(order))

# 5) 읽은 글을 출처로 인용하면 답이 나오고, 읽지 않은 글만 인용하면 '근거 부족'
steps_qa, _ = agent.run_steps("qa", {"message": "질문"}, toolbox=fake)
good = lambda *a: {"answer": "답이에요", "source_ids": ["0", "4"]}      # 4번 글은 읽지 않았다
answer, enough, sources, data = agent.final_answer("qa", {"message": "질문"}, steps_qa, "done", writer=good)
assert enough and [s["id"] for s in sources] == ["0"]
print("출처는 읽은 글만:", sources)

bad = lambda *a: {"answer": "답이에요", "source_ids": ["4"]}
answer, enough, sources, data = agent.final_answer("qa", {"message": "질문"}, steps_qa, "done", writer=bad)
assert not enough and sources == [] and answer.startswith(NOT_ENOUGH) and "\n이유: " in answer
print("출처 없는 답변 거절:\n" + answer)

# 6) 글쓰기 보조 결과: 중복 가능성, 관련 글, 개선 제목, 추천 태그
steps_write, _ = agent.run_steps("write", draft, toolbox=fake)
writer = lambda *a: {"answer": "기존 글에 댓글을 다세요", "source_ids": ["0"], "improved_title": "더 나은 제목"}
answer, enough, sources, data = agent.final_answer("write", draft, steps_write, "done", writer=writer)
assert enough and data["level"] == "높음" and data["title"] == "더 나은 제목" and data["tags"] == ["b"]
assert [r["id"] for r in data["related"]][:2] == ["0", "1"]
print("글쓰기 보조 data:", {k: data[k] for k in ("level", "advice", "title", "tags")})

# 7) 비슷한 글이 없을 때: 중복 확인은 '낮음', 글쓰기 보조도 제목과 태그는 만든다 (근거 부족이 아님)
empty = dict(fake, search_posts=lambda query, limit: {"ok": True, "results": []})
steps_empty, _ = agent.run_steps("duplicate", draft, toolbox=empty)
answer, enough, sources, data = agent.final_answer("duplicate", draft, steps_empty, "done")
assert enough and data["level"] == "낮음" and sources == []
steps_empty, _ = agent.run_steps("write", draft, toolbox=empty)
answer, enough, sources, data = agent.final_answer("write", draft, steps_empty, "done", writer=writer)
assert enough and data["level"] == "낮음" and data["tags"] == ["b"]
print("비슷한 글 없음:", data["level"])

# 8) 질문 답변인데 글을 못 찾거나 AI가 실패하면 같은 문구 + 이유 한 줄
steps_empty, _ = agent.run_steps("qa", {"message": "질문"}, toolbox=empty)
answer, enough, *_ = agent.final_answer("qa", {"message": "질문"}, steps_empty, "done")
assert not enough and answer == f"{NOT_ENOUGH}\n이유: 주제와 관련된 글을 찾지 못했어요."

def crash(*a):
    raise RuntimeError("AI 오류")
answer, enough, *_ = agent.final_answer("qa", {"message": "질문"}, steps_qa, "done", writer=crash)
assert not enough and answer.startswith(NOT_ENOUGH) and "RuntimeError" in answer
broken_search = dict(fake, search_posts=broken_tool)
steps_broken, _ = agent.run_steps("write", draft, toolbox=broken_search)
answer, enough, *_ = agent.final_answer("write", draft, steps_broken, "done")
assert not enough and "일부러 낸 에러" in answer
print("근거 없음 / 실패 문구:", answer.replace("\n", " | "))

# 9) 낱말 규칙으로 종류가 하나로 정해지면 Gemini를 부르지 않는다 (애매한 요청만 Gemini)
cases = {"프로세스와 스레드 차이를 설명한 글을 찾아줘": "qa", "이 질문을 새 글로 올려도 될까?": "duplicate",
         "제목과 태그를 추천해줘": "write", "이 게시글 댓글 흐름을 정리해줘": "summary", "태그 점검해 줘": "check"}
for message, expected in cases.items():
    hits = [m for m, words in agent.KEYWORDS.items() if any(w in message for w in words)]
    print("  ", message, "->", hits)
    assert agent.choose_mode(message) == (expected, "keyword"), message
print("낱말 규칙 종류 선택:", len(cases), "개 통과")
