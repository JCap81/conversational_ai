import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

# My harness needs to know the following to function properly: 
# 1. what's the prompt;
# 2. what's my MCP and the available tools & prompts;
# 3. what's my LLM.
# Then it can orchestrate and loop until the prompt is satisfied.

# 1. This is my hardcoded prompt.
prompt = "Tell me how many parts do we have in our inventory at the moment. " \
"I want you to count each individual part and not add the amount of on hand."

# 2. use the function below to connect to MCP and get the list of tools available and their description. 
# This will require the conversion tool to match the request to LLM.

# 3. Harness will take 1 and 2 and make an API call to the LLM.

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