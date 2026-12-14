# Day 4 - MCP 서버: tools.py의 함수 3개를 AI가 부를 수 있는 도구로 연다
# 주의: MCP(stdio)는 print 출력 통로로 대화하므로 여기서는 print를 쓰지 않는다
import json

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import CallToolResult, TextContent

import tools


class LoggedMCP(FastMCP):
    """타입이 틀리거나 인자가 빠진 요청은 MCP가 함수를 부르기 전에 거절한다.
    그런 요청도 로그에 남기고, 다른 오류와 같은 {"ok": false} 모양으로 돌려준다."""

    async def call_tool(self, name, arguments):
        try:
            return await super().call_tool(name, arguments)
        except ToolError as error:      # 함수 안의 에러는 tools.logged가 이미 처리한다
            result = tools.fail("도구 이름이나 입력값의 형식이 잘못됐어요.")
            args_text = json.dumps(arguments, ensure_ascii=False, default=str)[:200]
            reason = " ".join(str(error).split())[:200]       # 자세한 이유는 로그에만, 한 줄로
            tools.logger.info("%s args=%s ok=False error=%s reason=%s", name, args_text, result["error"], reason)
            text = json.dumps(result, ensure_ascii=False)
            return CallToolResult(content=[TextContent(type="text", text=text)], isError=True)


mcp = LoggedMCP("jungle-board")

# 함수 이름 = 도구 이름, 함수 설명(""" """) = 도구 설명, 인자 타입 = 입력 형식
mcp.tool()(tools.search_posts)
mcp.tool()(tools.get_post)
mcp.tool()(tools.suggest_tags)

if __name__ == "__main__":
    mcp.run()
