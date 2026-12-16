// Day 1 - 작성 화면 (static/js/write.js)

// TODO 1. 저장 버튼 클릭 알아채기
document.getElementById("save-btn").addEventListener("click", () => {

    // TODO 2. 입력칸의 값 읽기, 비어 있으면 알려주기
    const author = document.getElementById("author").value.trim();
    const title = document.getElementById("title").value.trim();
    const body = document.getElementById("body").value.trim();
    const tags = document.getElementById("tags").value.trim();

    if (!title || !body || !author) {
        alert("제목, 본문, 작성자를 입력해 주세요.");
        return;
    }

    // TODO 3. POST /api/posts 요청 보내기
    fetch("/api/posts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: title, body: body, author: author, tags: tags })
    })
        .then(response => response.json())
        .then(result => {
            // TODO 4. 성공하면 목록 화면으로 이동하기
            if (result.result === "success") {
                location.href = "/";
            } else {
                alert(result.msg || "저장에 실패했습니다.");
            }
        });
});

// Day 5 - AI로 점검 버튼: 작성 중인 제목과 본문을 Agent에게 보내고 결과를 보여준다
const checkButton = document.getElementById("ai-check-btn");
const resultBox = document.getElementById("ai-result");

checkButton.addEventListener("click", async () => {
    const title = document.getElementById("title").value.trim();
    const body = document.getElementById("body").value.trim();

    if (!title || !body) {
        alert("제목과 본문을 먼저 입력해 주세요.");
        return;
    }

    checkButton.disabled = true;                   // 답이 올 때까지 두 번 누르지 못하게
    resultBox.hidden = false;
    resultBox.textContent = "AI가 점검하는 중이에요... (10~20초)";

    try {
        // mode "write": 초안을 보고 중복 확인, 제목 개선, 태그 추천을 해 달라는 뜻
        const response = await fetch("/api/agent/run", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ mode: "write", title: title, body: body })
        });
        const result = await response.json();

        if (result.error) {
            resultBox.textContent = result.error;
            return;
        }
        showResult(result);
    } catch (error) {
        resultBox.textContent = "서버에 연결하지 못했어요.";
        console.error(error);
    } finally {
        checkButton.disabled = false;
    }
});

// 태그(tag) 하나를 만들어 결과 칸에 붙인다. textContent라서 글에 <script>가 있어도 실행되지 않는다
function add(tag, text, parent = resultBox) {
    const element = document.createElement(tag);
    element.textContent = text;
    parent.appendChild(element);
    return element;
}

// 누르면 입력칸에 값을 넣어 주는 작은 버튼
function addApplyButton(parent, inputId, value) {
    const button = add("button", "반영", parent);
    button.type = "button";
    button.addEventListener("click", () => {
        document.getElementById(inputId).value = value;
    });
}

// 게시글 링크 목록. 새 탭으로 열어야 쓰던 글이 안 사라진다
function addPostLinks(list) {
    const ul = add("ul", "");
    list.forEach(post => {
        const label = post.score ? `${post.title} (유사도 ${post.score})` : post.title;
        const link = add("a", label, add("li", "", ul));
        link.href = `/posts/${post.id}`;
        link.target = "_blank";
    });
}

// 점검 결과를 항목별로 화면에 그리기. result.data에 중복 가능성, 관련 글, 개선 제목, 태그가 들어 있다
function showResult(result) {
    resultBox.textContent = "";
    const data = result.data;

    add("p", result.answer).style.whiteSpace = "pre-wrap";

    if (data.level) {
        add("h3", `중복 가능성: ${data.level}`);
        add("p", data.advice);                     // 새 글 작성 / 기존 글에 댓글 제안
        if (data.related.length === 0) {
            add("p", "관련 게시글이 없어요.");
        } else {
            add("h3", "관련 게시글");
            addPostLinks(data.related);
        }
    }
    if (data.title) {
        add("h3", "개선된 제목");
        addApplyButton(add("p", data.title), "title", data.title);
    }
    if (data.tags) {
        add("h3", "추천 태그");
        addApplyButton(add("p", data.tags.join(", ")), "tags", data.tags.join(", "));
    }

    add("h3", "사용한 도구");
    add("p", result.tool_calls.map(call => call.tool).join(" → "));
}
