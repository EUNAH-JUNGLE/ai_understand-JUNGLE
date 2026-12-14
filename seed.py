# Day 1 - 연습용 게시글 30개 넣기 (주제: 정글 Q&A)
from db import posts          # db.py에서 만든 posts 컬렉션 가져오기

# 게시글 재료: (제목, 본문, 태그) 묶음 30개
QUESTIONS = [
    ("Flask 서버는 어떻게 켜나요?", "app.py를 만들었는데 실행법을 모르겠어요. python app.py를 치면 켜지고, 브라우저에서 127.0.0.1:5000으로 확인해요.", ["Flask"]),
    ("venv는 왜 만드나요?", "프로젝트마다 라이브러리 버전이 섞이지 않게 하려고 써요. python -m venv venv로 만들고 activate로 켜요.", ["파이썬", "venv"]),
    ("pip install 했는데 모듈이 없다고 떠요", "ModuleNotFoundError가 났어요. 가상환경을 켜지 않고 설치했는지 확인하고, venv를 켠 뒤 다시 설치해 보세요.", ["파이썬", "pip"]),
    ("ObjectId가 뭔가요?", "MongoDB가 글마다 자동으로 붙이는 고유 번호예요. 문자열 id로 찾으려면 ObjectId()로 바꿔야 해요.", ["MongoDB"]),
    ("insert_one과 insert_many 차이가 뭐예요?", "insert_one은 문서 하나를, insert_many는 리스트에 담긴 여러 문서를 한 번에 저장해요.", ["MongoDB"]),
    ("find와 find_one은 어떻게 다른가요?", "find는 조건에 맞는 문서를 여러 개 돌려주고, find_one은 하나만 돌려줘요. 없으면 None이 나와요.", ["MongoDB"]),
    ("GET과 POST는 언제 쓰나요?", "GET은 데이터를 가져올 때, POST는 새 데이터를 보내서 저장할 때 써요. 글 작성은 POST예요.", ["Flask", "HTTP"]),
    ("jsonify는 왜 쓰나요?", "파이썬 딕셔너리나 리스트를 JSON 응답으로 바꿔 줘요. ObjectId는 먼저 문자열로 바꿔야 해요.", ["Flask"]),
    ("404와 400은 뭐가 달라요?", "404는 찾는 글이 없을 때, 400은 요청 자체가 잘못됐을 때 써요. 예를 들면 제목이 비어 있을 때예요.", ["HTTP"]),
    ("주소의 <id>는 무슨 뜻인가요?", "@app.route('/posts/<id>')처럼 쓰면 주소의 그 자리 글자가 함수의 id 인자로 들어와요.", ["Flask"]),
    ("fetch는 뭐 하는 함수인가요?", "브라우저에서 서버에 요청을 보내는 함수예요. 응답이 오면 response.json()으로 데이터를 꺼내요.", ["자바스크립트"]),
    ("async와 await는 왜 붙이나요?", "서버 응답처럼 시간이 걸리는 일을 기다렸다가 다음 줄을 실행하려고 써요. await는 async 함수 안에서 써요.", ["자바스크립트"]),
    ("innerHTML과 textContent 중 뭘 써야 해요?", "사용자가 쓴 글은 textContent로 넣으세요. innerHTML은 태그가 실행될 수 있어서 위험해요.", ["자바스크립트", "보안"]),
    ("querySelector는 어떻게 쓰나요?", "CSS 선택자로 화면 요소를 찾는 함수예요. document.querySelector('#title')처럼 써요.", ["자바스크립트"]),
    ("CORS 에러는 왜 나나요?", "화면과 API의 주소(출처)가 다르면 브라우저가 막아요. 같은 Flask 서버에서 띄우면 안 생겨요.", ["HTTP", "Flask"]),
    ("git add, commit, push 순서가 헷갈려요", "add로 올릴 파일을 고르고, commit으로 기록을 남기고, push로 GitHub에 보내요.", ["git"]),
    (".gitignore는 왜 필요한가요?", "venv나 .env처럼 올리면 안 되는 파일을 git이 무시하게 적어 두는 파일이에요.", ["git"]),
    ("API 키를 실수로 올렸어요", "커밋에서 지워도 기록에 남아요. 바로 키를 폐기하고 새로 발급받는 게 가장 먼저예요.", ["git", "보안"]),
    ("load_dotenv는 뭘 해 주나요?", ".env 파일에 적은 값을 환경변수로 읽어 와요. 그다음 os.getenv로 꺼내 써요.", ["파이썬", "보안"]),
    ("RAG가 뭔가요?", "질문과 관련된 글을 먼저 찾아서 LLM에게 함께 주고 답하게 하는 방법이에요.", ["AI", "RAG"]),
    ("chunk로는 왜 나누나요?", "긴 글을 통째로 넣으면 찾기가 부정확해져요. 작은 조각으로 나누고 조금씩 겹치게 해요.", ["AI", "RAG"]),
    ("embedding은 뭔가요?", "글의 뜻을 숫자 목록으로 바꾼 거예요. 뜻이 비슷한 글일수록 숫자도 가깝게 나와요.", ["AI", "RAG"]),
    ("top-k는 무슨 뜻인가요?", "질문과 가장 비슷한 조각을 위에서 k개만 고르는 거예요. k가 3이면 3개를 써요.", ["AI", "RAG"]),
    ("AI가 없는 내용을 지어내요", "이런 환각을 줄이려면 근거 글의 출처를 함께 보여 주고, 근거가 없으면 모른다고 답하게 해요.", ["AI"]),
    ("MCP tool은 뭔가요?", "AI가 게시글 검색 같은 기능을 직접 호출할 수 있게 정해진 형식으로 열어 둔 도구예요.", ["AI", "MCP"]),
    ("Agent는 챗봇과 뭐가 달라요?", "Agent는 필요한 도구를 스스로 고르고 결과를 보면서 여러 단계를 이어서 처리해요.", ["AI", "Agent"]),
    ("Gemini 모델이 404라고 나와요", "모델 이름이 틀렸거나 더 이상 지원하지 않을 때 나요. 사용 가능한 모델 목록을 확인해 보세요.", ["AI", "Gemini"]),
    ("PowerShell에서 한글이 ?로 저장돼요", "요청 본문이 UTF-8이 아니어서 그래요. 본문을 UTF-8 바이트로 바꿔 보내면 해결돼요.", ["PowerShell", "인코딩"]),
    ("서버를 고쳤는데 화면이 그대로예요", "Flask 서버를 껐다가 다시 켜고, 브라우저는 Ctrl+F5로 새로고침해 보세요.", ["Flask"]),
    ("MongoDB 연결이 안 돼요", "MongoDB 서비스가 켜져 있는지 먼저 확인하고, 접속 주소가 localhost:27017인지 보세요.", ["MongoDB"]),
]

# 재료를 app.py의 글 작성 API와 같은 모양의 게시글로 만들기
seed_posts = []
for i, (title, body, tags) in enumerate(QUESTIONS):
    seed_posts.append({
        "title": title,
        "body": body,
        "author": "조은아" if i % 2 == 0 else "민수",   # 번갈아 가며 작성자 정하기
        "tags": tags,
        "comments": [],
        "created_at": "2026-12-14",
    })

# 글 3개에 댓글 하나씩 달기 (댓글 모양은 app.py의 댓글 API와 같다)
for i in (2, 17, 27):
    seed_posts[i]["comments"].append({
        "author": "민수",
        "body": "저도 같은 문제였는데 해결됐어요.",
        "created_at": "2026-12-14",
    })

# 여러 번 실행해도 중복으로 쌓이지 않게, 기존 글을 모두 지우고 새로 넣기
posts.delete_many({})
posts.insert_many(seed_posts)
print(posts.count_documents({}))      # 몇 개 들어갔는지 출력 (30이 나와야 함)
