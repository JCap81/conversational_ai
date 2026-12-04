import asyncio

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from openai import OpenAI

# My harness needs to know the following to function properly: 
# 1. what's the prompt;
# 2. what's my MCP and the available tools & prompts;
# 3. what's my LLM.
# Then it can orchestrate and loop until the prompt is satisfied.

# 1. This is my hardcoded prompt.
prompt = "Tell me how many parts do we have in our inventory at the moment. " \
"I want you to count each individual part and not add the amount of on hand."

# 2. Use the function below to connect to MCP and get the list of tools available and their description. 
# This will require the conversion tool to match the request to LLM.

# 3. Call the openapi locally just to see what happens. 
# Take the prompt and just send it to openAI api and see what happens.

client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

completition = client.chat.completions.create(
    model="qwen2.5-vl-7b-instruct",
    messages=[
        {"role":"user", "content":prompt}
    ],
    temperature=0.7
)

print(completition.choices[0].message)

# 4. Harness will take 1 and 2 and make an API call to the LLM.

async def main():
    url = "http://127.0.0.1:8000/mcp"

    async with streamable_http_client(url) as (read, write):
        async with ClientSession(read, write) as session:

            await session.initialize()
            print("Connected to Signal Handler MCP Server!")

#            tools = await session.list_tools()
#            print("\nAvailable tools:")

#            for tool in tools.tools:
#                print(f" - {tool.name}: {tool.description}")


if __name__ == "__main__":
    asyncio.run(main())