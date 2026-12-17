# conversational_ai
Customer-facing AI agent that leverages mock data from the control tower to provide pertinent answers.

# Conversational AI Orchestrator (MCP Client)

A local, Python-based AI Orchestrator that connects a local LLM (via LM Studio) to an MCP (Model Context Protocol) server. This harness demonstrates the foundational "reasoning and acting" loop required for enterprise agentic workflows.

## 🏗 Architecture

This project acts as the **Harness** (or Orchestrator). It manages state, enforces guardrails, and translates schemas between the LLM and the MCP tools while keeping a persistent session open for multi-turn execution.

<!-- PLACEHOLDER 1: Architecture Diagram -->
![Architecture Diagram](docs/architecture.png)

~~~text
[ User Prompt ]
       │
       ▼
[ Orchestrator (Harness) ] ──(OpenAI Format + Tools)──> [ Local LLM (LM Studio) ]
       │                                                        │
       │                                                (Native Tool Call JSON)
       │                                                        ▼
       └────────(MCP JSON-RPC over Streamable HTTP)──> [ MCP Server (signal_handler) ]
                                                                 │
                                                                 ▼
                                                         [ Local Data (parts.json) ]
~~~

## ✨ Key Features

*   **Decoupled Architecture:** The orchestrator connects to the MCP server via HTTP (Streamable HTTP transport), meaning the AI brain and the data tools can run on different machines or be deployed independently.
*   **Schema Translation:** Dynamically converts MCP `Tool` objects (`inputSchema`) into the OpenAI function-calling format (`parameters`), stripping Pydantic metadata (`title` fields) to minimize prompt token overhead.
*   **Native Tool Calling:** Verified end-to-end with **`prism-ml/bonsai-27b`**, which returns structured `tool_calls` and `finish_reason: "tool_calls"` rather than text-wrapped JSON.
*   **Local-First:** Runs entirely on local hardware using LM Studio to eliminate API costs and protect data privacy during development.
*   **Asynchronous Execution:** Built on Python's `asyncio` and the official `mcp` SDK for non-blocking I/O.

## 🚀 Getting Started

### Prerequisites
1.  **Python 3.10+**
2.  **LM Studio:** Download and load a model with **native tool use** capability. Tested and recommended: `prism-ml/bonsai-27b` (ternary or 1-bit). Avoid vision/coder-only variants (e.g., `Qwen2.5-VL` or `Qwen2.5-Coder`) if you need native `tool_calls`.
3.  **Signal Handler MCP Server:** The target server must be running locally (`http://127.0.0.1:8000/mcp`).

### Installation

~~~bash
# Clone the repository
git clone https://github.com/JCap81/conversational_ai.git
cd conversational_ai

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\activate

# Install dependencies
pip install openai mcp python-dotenv
~~~

### Configuration
Create a `.env` file in the root directory:
~~~env
OPENAI_API_KEY="lm-studio"
OPENAI_BASE_URL="http://localhost:1234/v1"
MCP_SERVER_URL="http://127.0.0.1:8000/mcp"
~~~

### Running the Orchestrator
1.  Start your `signal_handler` MCP server in Terminal 1:
    ~~~bash
    python mcp_server/server.py
    ~~~
2.  Start the LM Studio local server and load `prism-ml/bonsai-27b`.
3.  Run the orchestrator in Terminal 2:
    ~~~bash
    python src/client.py
    ~~~

## 🛡 Guardrails & Loop Lifecycle

The orchestrator runs a bounded reasoning loop and terminates cleanly on one of four conditions:
1.  **Success:** Model returns a final answer (`finish_reason == "stop"` with non-empty content).
2.  **No Answer:** Model stops without content or refuses to answer.
3.  **Technical Error:** Network failure, invalid JSON in `arguments`, unknown tool name, or MCP transport error.
4.  **Hard Limit (Failsafe):** Maximum turns reached (`MAX_TURNS`) to prevent infinite loops.

> **Design note:** Business-level tool errors (e.g., "Part NC-1008 not found") are serialized back to the model as `role: "tool"` content rather than crashing the loop, allowing the model to recover or report the issue.

<!-- PLACEHOLDER 2: Successful Tool Call -->
*Successful orchestration: Bonsai 27B reasons about tool descriptions, selects `total_number_of_parts`, and returns a native `tool_calls` object.*
![Successful Tool Call](docs/success.png)

<!-- PLACEHOLDER 3: Guardrail / Error Handling -->
*Guardrail in action: The orchestrator catches malformed arguments or MCP errors and exits gracefully without crashing.*
![Guardrail Error Handling](docs/guardrail.png)

## 🧠 Lessons Learned & Token Economics

*   **Tool definitions are prompt tokens:** Passing 4 tools adds ~550–660 prompt tokens on every turn. On API backends, keep the tools block byte-stable for prefix caching, filter tools by intent, and strip Pydantic `title` noise.
*   **Model templates matter more than parameters:** A model without a native tool template (e.g., `Qwen2.5-VL`) will silently drop tools; others (`Qwen2.5-Coder`) fall back to text JSON inside markdown fences.
*   **Reasoning token overhead:** Hybrid reasoning models like Bonsai 27B generate ~220 reasoning tokens per turn (`reasoning_tokens`). Keep `Preserve Thinking` disabled in LM Studio to avoid bloating historical context in multi-turn loops.

## 🔮 Next Steps for Production

*   **Persistent MCP Session:** Keep one `ClientSession` open across the entire conversation instead of reconnecting per call.
*   **Intent-Based Tool Filtering:** Retrieve only top-k relevant tools per turn to cut prompt overhead.
*   **Schema Validation:** Strict validation on LLM `arguments` before dispatching to MCP.
*   **Audit Logging:** Structured logs of every tool call, argument, and result for compliance.
*   **Prompt Caching Hooks:** For OpenAI/Anthropic deployments, pin tool definitions at the prefix for cache hits.

---
*Built as part of a learning journey transitioning from Enterprise Architecture to Agentic AI Systems.*