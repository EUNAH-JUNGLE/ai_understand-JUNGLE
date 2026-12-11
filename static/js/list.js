
// Day 1 - 목록 화면

// TODO 1. GET /api/posts 요청 보내기
fetch("/api/posts")
    .then(response => response.json())
    .then(posts => {

        // TODO 2. 받은 게시글을 하나씩 화면에 추가하기
        const postContainer = document.getElementById("post-container");
        postContainer.innerHTML = "";

        posts.forEach(post => {
            const postElement = document.createElement("div");
            postElement.className = "post-item";
            postElement.innerHTML = `
                <span>
                    <a href="/posts/<id>">
                        ${post.title}
                    </a>
                </span>
                <span>${post.author}</span>
                <span>${post.tags.join(", ")}</span>
                <span>${post.created_at}</span>
            `;
            postContainer.appendChild(postElement);
        });
    })
    .catch(error => {
        console.error("게시글 불러오기 실패:", error);
    });
