// Day 3 - AI 도우미 화면

const form = document.getElementById("ask-form");
const button = document.getElementById("ask-btn");
const answerBox = document.getElementById("answer");
const sourceList = document.getElementById("sources");

form.addEventListener("submit", async (event) => {
    event.preventDefault();                 // form의 기본 동작(새로고침) 막기

    const question = document.getElementById("question").value.trim();
    if (!question) {
        return;
    }

    button.disabled = true;                 // 답이 올 때까지 두 번 누르지 못하게
    answerBox.textContent = "답을 찾는 중이에요...";
    sourceList.innerHTML = "";

    try {
        const response = await fetch("/api/rag/ask", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question: question })
        });
        const result = await response.json();

        if (result.error) {
            answerBox.textContent = result.error;
            return;
        }

        answerBox.textContent = result.answer;

        // 참고한 게시글을 링크로 보여주기
        result.sources.forEach(source => {
            const item = document.createElement("li");
            const link = document.createElement("a");
            link.href = `/posts/${source.id}`;
            link.textContent = `참고: ${source.title} (ID ${source.id})`;
            item.appendChild(link);
            sourceList.appendChild(item);
        });
    } catch (error) {
        answerBox.textContent = "서버에 연결하지 못했어요.";
        console.error(error);
    } finally {
        button.disabled = false;
    }
});
