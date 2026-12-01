
import asyncio

from mcp.client.stdio import stdio_client, StdioServerParameters #starts and connects to the MCP server
from mcp.client.session import ClientSession #manages MCP protocol communication over that connection.


async def main():

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "mcp_server.py"],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("\nConnected to MCP server!")

            result = await session.list_tools()
            print("\nAvailable tools:")
            for tool in result.tools:
                print(f"- {tool.name}: {tool.description}")

            print("\nCalling list_notes...")
            result = await session.call_tool("list_notes", arguments={})
            print("\nTool response:")
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)

            print("\nCalling search_notes...")
            result = await session.call_tool(
                "search_notes",
                arguments={"keyword": "MCP"},
            )
            print("\nSearch response:")
            for item in result.content:
                if hasattr(item, "text"):
                    print(item.text)


if __name__ == "__main__":
    asyncio.run(main())
