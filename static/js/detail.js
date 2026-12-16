// Day 1 - 상세 화면 (static/js/detail.js)

// TODO 1. 주소에서 게시글 id 알아내기
// 예: /posts/6b1bac... 에서 마지막 칸만 꺼낸다
const postId = window.location.pathname.split("/").pop();

// TODO 2. GET /api/posts/<id> 요청 보내고 화면에 채우기
function loadPost() {
    fetch(`/api/posts/${postId}`)
        .then(response => response.json())
        .then(post => {
            if (post.error) {
                document.getElementById("post-title").textContent = post.error;
                return;
            }

            document.getElementById("post-title").textContent = post.title;
            document.getElementById("post-author").textContent = post.author;
            document.getElementById("post-date").textContent = post.created_at;
            document.getElementById("post-body").textContent = post.body;

            const tagBox = document.getElementById("post-tags");
            tagBox.innerHTML = "";
            post.tags.forEach(tag => {
                const span = document.createElement("span");
                span.textContent = tag;
                tagBox.appendChild(span);
            });

            renderComments(post.comments);
        })
        .catch(error => {
            console.error("게시글 불러오기 실패:", error);
        });
}

function renderComments(comments) {
    const list = document.getElementById("comment-list");
    list.innerHTML = "";

    if (comments.length === 0) {
        list.innerHTML = "<p>아직 댓글이 없어요.</p>";
        return;
    }

    comments.forEach(c => {
        const div = document.createElement("div");
        div.className = "comment-item";
        div.textContent = `${c.author} (${c.created_at}): ${c.body}`;
        list.appendChild(div);
    });
}

// TODO 3. 댓글 저장 버튼을 누르면 POST 요청 보내기
document.getElementById("comment-submit").addEventListener("click", () => {
    const author = document.getElementById("comment-author").value.trim();
    const body = document.getElementById("comment-body").value.trim();

    if (!author || !body) {
        alert("작성자와 댓글 내용을 입력해 주세요.");
        return;
    }

    fetch(`/api/posts/${postId}/comments`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ author: author, body: body })
    })
        .then(response => response.json())
        .then(result => {
            if (result.result === "success") {
                // TODO 4. 저장 후 댓글 목록 새로 보여주기
                document.getElementById("comment-body").value = "";
                loadPost();
            } else {
                alert(result.msg || result.error);
            }
        });
});

loadPost();

// Day 5 - AI 요약 버튼: Agent에게 이 글의 댓글 요약을 시킨다
const summaryButton = document.getElementById("ai-summary-btn");

summaryButton.addEventListener("click", async () => {
    const box = document.getElementById("ai-summary");
    summaryButton.disabled = true;                 // 답이 올 때까지 두 번 누르지 못하게
    box.textContent = "댓글을 요약하는 중이에요...";

    try {
        // mode "summary" + post_id: 이 글(postId)만 읽고 댓글까지 요약해 달라는 뜻
        const response = await fetch("/api/agent/run", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ mode: "summary", post_id: postId })
        });
        const result = await response.json();

        // tool_calls는 Agent가 부른 도구 목록이라, 이름만 뽑아서 보여준다
        box.textContent = result.error
            ? result.error
            : `${result.answer}\n\n사용한 도구: ${result.tool_calls.map(call => call.tool).join(", ")}`;
    } catch (error) {
        box.textContent = "서버에 연결하지 못했어요.";
        console.error(error);
    } finally {
        summaryButton.disabled = false;
    }
});
