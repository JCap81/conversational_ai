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
async def get_tools():
    url = "http://127.0.0.1:8000/mcp"
    
    async with streamable_http_client(url) as (read, write):  # noqa: SIM117
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.list_tools()
            return result.tools

# 3. Conversion tool
def convert_mcp_tools(mcp_tools):
    
    expected_tools = [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": (t.description or "").strip(),
                "parameters": t.input_schema,
            },
        }
        for t in mcp_tools
    ]

    return expected_tools

# 4. Call the openapi locally just to see what happens. 
# Take the prompt and just send it to openAI api and see what happens.

# My harness loops until:
# 1. succes criteria
# 2. fail criteria
# 3. technical error
# 4. max loop hard limit (failsafe)

# for turn in range(MAX_TURNS):
#     1. Send messages (+ tools) to model
#     2. Inspect response:
#          - finish_reason == "tool_calls" → execute tools, append results, continue
#          - finish_reason == "stop"       → model gave a final answer → break (success)
#          - finish_reason == "length"     → hit context limit → break (failure)
#          - exception / HTTP error / bad JSON → break (technical error)
# else:
#     → break (loop hard limit / failsafe)

async def chat_with_openAI():
    
    client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

    tools = await get_tools()   # getting the list of tools
    expected_tools = convert_mcp_tools(tools) # converting the list of tools to match openAI signature

    completition = client.chat.completions.create(
        model = "prism-ml/bonsai-27b",
        messages = [
            {"role":"user", "content":prompt},
        ],
        temperature = 0.7,
        tools = expected_tools
    )

    print(completition.choices[0].message)


if __name__ == "__main__":
    asyncio.run(chat_with_openAI())