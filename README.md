# conversational_ai
Customer facing AI agent that leverages the mock data from the control tower to provide pertinent answers.

# Conversational AI Orchestrator (MCP Client)

A local, Python-based AI Orchestrator that connects a local LLM (via LM Studio) to an MCP (Model Context Protocol) server. This harness demonstrates the foundational "reasoning and acting" loop required for enterprise agentic workflows.

## 🏗 Architecture

This project acts as the **Harness** (or Orchestrator). It manages the state, enforces guardrails, and translates schemas between the LLM and the MCP tools.

<!-- PLACEHOLDER 1: Architecture Diagram -->
![Architecture Diagram](docs/architecture.png)

[ User Prompt ] 
       │
       ▼
[ Orchestrator ] ──(OpenAI Format)──> [ Local LLM (LM Studio) ]
       │                                      │
       │                                (Tool Call JSON)
       │                                      ▼
       └────────(MCP JSON-RPC over HTTP)──> [ MCP Server (signal_handler) ]
                                                  │
                                                  ▼
                                          [ Local Data (parts.json) ]

## ✨ Key Features

*   **Decoupled Architecture:** The orchestrator connects to the MCP server via HTTP (Streamable HTTP transport), meaning the AI brain and the data tools can run on different machines or be deployed independently.
*   **Schema Translation:** Includes a translation layer that dynamically converts MCP tool schemas (`inputSchema`) into the OpenAI/LM Studio function-calling format (`parameters`).
*   **Local-First:** Runs entirely on local hardware using LM Studio (Qwen 2.5) to eliminate API costs and protect data privacy during development.
*   **Asynchronous Execution:** Built on Python's `asyncio` and the official `mcp` SDK for non-blocking I/O.

## 🚀 Getting Started

### Prerequisites
1.  **Python 3.10+**
2.  **LM Studio:** Download and load a model capable of tool calling (e.g., `Qwen-2.5-7B-Instruct`).
3.  **Signal Handler MCP Server:** The target server must be running locally (`http://localhost:8000/mcp`).

### Installation

# Clone the repository
git clone https://github.com/JCap81/conversational_ai.git
cd conversational_ai

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .\.venv\Scripts\activate

# Install dependencies
pip install openai mcp python-dotenv

### Configuration
Create a `.env` file in the root directory:
OPENAI_API_KEY="lm-studio"
OPENAI_BASE_URL="http://localhost:1234/v1"
MCP_SERVER_URL="http://127.0.0.1:8000/mcp"

### Running the Orchestrator
1.  Start your `signal_handler` MCP server in Terminal 1.
2.  Start the LM Studio local server.
3.  Run the orchestrator in Terminal 2:
    python src/client.py

## 🛡 Enterprise Guardrails & Demo

<!-- PLACEHOLDER 2: Successful Tool Call -->
*Successful orchestration: The LLM recognizes the user's intent, calls the MCP tool, and formulates a response.*
![Successful Tool Call](docs/success.png)

<!-- PLACEHOLDER 3: Guardrail / Error Handling -->
*Guardrail in action: The MCP server returns an error (e.g., part not found), and the orchestrator prevents a crash by handling the exception gracefully.*
![Guardrail Error Handling](docs/guardrail.png)

### Next Steps for Production
This prototype implements the core reasoning loop. To transition to production, the following guardrails must be added to the Orchestrator:
*   **Max Iterations:** Prevent infinite loops if the LLM gets stuck.
*   **Schema Validation:** Catch malformed JSON from the LLM before passing it to the MCP server.
*   **Audit Logging:** Log every tool call, argument, and result for compliance.

---
*Built as part of a learning journey transitioning from Enterprise Architecture to Agentic AI Systems.*