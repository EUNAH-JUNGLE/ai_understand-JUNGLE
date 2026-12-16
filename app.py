# Day 1 - Flask 서버. 위에서부터 하나씩 직접 작성하고, 하나 끝날 때마다 실행해 보기.

# TODO 1. 필요한 도구 가져오기 (Flask, 그리고 db.py에서 만든 것)
from flask import Flask,jsonify,request,render_template
from db import posts
from rag import ask
from agent import MODES, run_agent
from bson.objectid import ObjectId
from datetime import datetime

# TODO 2. Flask 앱 만들기
app = Flask(__name__)   

# TODO 3. 화면 주소 3개: 목록, 상세, 작성 (templates 폴더의 HTML을 보여주기)
#   확인: 브라우저에서 화면 3개가 열린다
# 메인 페이지
@app.route("/")
def index():
    return render_template("index.html")

# 게시글 상세 페이지
@app.route("/posts/<id>")
def detail(id):
    return render_template("detail.html")

# 글 작성 페이지
@app.route("/write")
def write():
    return render_template("write.html")

# TODO 4. GET /api/posts  (게시글 목록)
#   받는 것: 없음
#   돌려주는 것: 게시글들의 id, 제목, 작성자, 태그, 작성일
@app.route("/api/posts")
def get_api_posts():
    str_list = list(posts.find({}, {
        "title": 1,
        "author": 1,
        "tags": 1,
        "created_at": 1
    }))

    for n in str_list:
        n["_id"] = str(n["_id"])

    return jsonify(str_list)

# TODO 5. GET /api/posts/<id>  (게시글 상세)
#   받는 것: 게시글 id
#   돌려주는 것: 본문과 댓글까지 전부. 없는 id면 어떻게 할지도 정하기
@app.route("/api/posts/<id>")
def get_api_posts_id(id):
    try:
        str_list = posts.find_one({"_id": ObjectId(id)})

        if str_list is None:
            return jsonify({"error": "존재하지 않는 게시글입니다."}), 404

        str_list["_id"] = str(str_list["_id"])

        return jsonify(str_list)

    except Exception:
        return jsonify({"error": "잘못된 게시글 ID입니다."}), 400


# TODO 6. POST /api/posts  (게시글 작성)
#   받는 것: 제목, 본문, 작성자, 태그(쉼표로 구분한 글자)
#   할 일: 빈 값 확인 -> 태그 나누기 -> 작성일 붙이기 -> 저장
@app.route("/api/posts", methods=["POST"])
def post_api_posts():
    # 1. 빈 값 확인
    data = request.get_json()

    if not data or not data.get("title") or not data.get("body") or not data.get("author"):
        return jsonify({"result": "fail", "msg": "필수 값이 없습니다."}), 400

    # 2. 태그 나누기
    tags = [tag.strip() for tag in data.get("tags", "").split(",") if tag.strip()]

    # 3. 작성일 붙이기
    created_at = datetime.now().strftime("%Y-%m-%d")

    # 4. 저장
    doc = {
        "title": data.get("title"),
        "body": data.get("body"),
        "author": data.get("author"),
        "tags": tags,
        "comments": [],
        "created_at": created_at
    }

    posts.insert_one(doc)

    return jsonify({"result": "success"})

# TODO 7. POST /api/posts/<id>/comments  (댓글 작성)
#   받는 것: 게시글 id, 댓글 작성자, 댓글 내용
#   할 일: 그 게시글의 댓글 목록에 하나 추가
@app.route("/api/posts/<id>/comments", methods=["POST"])
def post_api_posts_id_comments(id):
    str_list = posts.find_one({"_id": ObjectId(id)})

    if str_list is None:
        return jsonify({"error": "존재하지 않는 게시글입니다."}), 404
    
    # 빈 값 확인
    data = request.get_json()
    if not data or not data.get("author") or not data.get("body") :
        return jsonify({"result": "fail", "msg": "필수 값이 없습니다."}), 400

    created_at = datetime.now().strftime("%Y-%m-%d")

    comment = {
    "author": data.get("author"),
    "body": data.get("body"),
    "created_at": created_at
}

    posts.update_one ({ "_id": ObjectId(id)}, {"$push": {"comments": comment}} )
    return jsonify({"result": "success"})

# Day 3 - AI 도우미 화면
@app.route("/ask")
def ask_page():
    return render_template("ask.html")

# Day 3 - POST /api/rag/ask  (게시글을 근거로 답하기)
#   받는 것: question
#   돌려주는 것: answer, enough(근거가 충분했는지), sources(참고 게시글 id와 제목)
@app.route("/api/rag/ask", methods=["POST"])
def post_api_rag_ask():
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()

    if not question or len(question) > 500:
        return jsonify({"error": "질문을 1~500자로 입력해 주세요."}), 400

    try:
        return jsonify(ask(question))
    except Exception:
        app.logger.exception("RAG 실패")   # 자세한 이유는 서버 터미널에만 남기기
        return jsonify({"error": "AI 답변을 만들지 못했어요. 잠시 후 다시 시도해 주세요."}), 502

# Day 5 - POST /api/agent/run  (Agent 실행)
#   받는 것: message(주제나 요청 문장), mode(선택), title/body(글 초안), post_id(댓글을 요약할 글)
#   돌려주는 것: 종류, 답변, enough(근거가 충분했는지), sources(읽고 인용한 글), data(중복 가능성·태그 등), tool_calls(사용한 도구)
@app.route("/api/agent/run", methods=["POST"])
def post_api_agent_run():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON 형식으로 보내 주세요."}), 400

    # 아는 칸만 꺼내서 글자로 바꾸기
    req = {key: str(data[key]).strip() for key in ("message", "mode", "title", "body", "post_id") if data.get(key)}

    if not (req.get("message") or req.get("post_id") or (req.get("title") and req.get("body"))):
        return jsonify({"error": "message, post_id, 또는 title과 body가 필요해요."}), 400
    if len(req.get("message", "")) > 500 or len(req.get("title", "")) > 200 or len(req.get("body", "")) > 5000:
        return jsonify({"error": "message는 500자, title은 200자, body는 5000자까지예요."}), 400
    if "mode" in req and req["mode"] not in MODES:
        return jsonify({"error": "mode는 " + ", ".join(MODES) + " 중 하나여야 해요."}), 400

    try:
        return jsonify(run_agent(req))
    except Exception:
        app.logger.exception("Agent 실패")
        return jsonify({"error": "Agent를 실행하지 못했어요. 잠시 후 다시 시도해 주세요."}), 502

# TODO 8. 서버 실행하기
if __name__ == "__main__" :
    app.run()