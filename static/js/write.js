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
