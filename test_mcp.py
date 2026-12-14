# Day 4 - 테스트: MCP 서버를 켜고, 도구를 불러서 요청과 응답을 눈으로 확인하기
import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = os.path.dirname(os.path.abspath(__file__))


async def call(session, name, args):
    """도구 하나를 부르고 요청과 응답을 출력한다."""
    print(f"\n>>> 요청: {name} {json.dumps(args, ensure_ascii=False)}")
    result = await session.call_tool(name, args)
    text = result.content[0].text
    print(f"<<< 응답: {text}")
    return {} if result.isError else json.loads(text)


async def main():
    # 지금 쓰는 파이썬(venv)으로 mcp_server.py를 자식 프로그램으로 켠다
    server = StdioServerParameters(
        command=sys.executable,
        args=[os.path.join(HERE, "mcp_server.py")],
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("도구 목록:", [t.name for t in tools.tools])

            # 정상 요청
            found = await call(session, "search_posts", {"query": "venv", "limit": 3})
            if found.get("results"):
                await call(session, "get_post", {"post_id": found["results"][0]["id"]})
            await call(session, "suggest_tags", {"title": "pip 설치 오류", "body": "가상환경에서 모듈을 못 찾아요."})

            # 잘못된 요청: 오류 응답이 나와야 정상
            await call(session, "search_posts", {"query": ""})
            await call(session, "get_post", {"post_id": "1234"})
            await call(session, "get_post", {"post_id": "0" * 24})
            await call(session, "search_posts", {"query": "venv", "limit": "abc"})   # 타입이 틀림
            await call(session, "get_post", {})                                      # 인자가 빠짐


if __name__ == "__main__":
    asyncio.run(main())
