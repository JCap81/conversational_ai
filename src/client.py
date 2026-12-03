import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def main():
    url = "http://127.0.0.1:8000/mcp"

    async with streamable_http_client(url) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()
            print("Connected to Signal Handler MCP Server!")

            tools = await session.list_tools()
            print("\nAvailable tools:")

            for tool in tools.tools:
                print(f" - {tool.name}: {tool.description}")


if __name__ == "__main__":
    asyncio.run(main())