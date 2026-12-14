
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
            // textContent는 <id> 같은 글자도 태그가 아니라 글자 그대로 보여준다
            const titleCell = document.createElement("span");
            const link = document.createElement("a");
            link.href = `/posts/${post._id}`;
            link.textContent = post.title;
            titleCell.appendChild(link);
            postElement.appendChild(titleCell);

            [post.author, post.tags.join(", "), post.created_at].forEach(value => {
                const cell = document.createElement("span");
                cell.textContent = value;
                postElement.appendChild(cell);
            });
            postContainer.appendChild(postElement);
        });
    })
    .catch(error => {
        console.error("게시글 불러오기 실패:", error);
    });
