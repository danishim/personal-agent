# Building a Local AI Agent from Scratch

A hands-on learning project to understand how a tool-using AI agent works by building one in Python from scratch, using a local LLM served by Ollama. The project deliberately avoids agent frameworks so the core mechanics—LLM interaction, tool definitions, tool selection, execution, feedback, and orchestration—are visible and understandable.

> **Project progress:** Phases 1–9 completed. Phase 9 added reliability and security safeguards to the agent.

## Goals

- Understand the difference between an LLM, an LLM runtime, and an agent application.
- Run an LLM locally and call it from Python.
- Define tools and expose their schemas to the LLM.
- Process tool calls and execute Python functions through a dispatcher.
- Return tool results to the LLM and let it produce a response.
- Implement an agent loop that supports iterative tool use.
- Organize the application into reusable modules without an agent framework.
- Add foundational reliability and security safeguards, including validation, execution limits, error handling, prompt-injection defenses, and audit logging.

## Technology stack

- **Python** — application logic and orchestration
- **Ollama** — local LLM runtime and API
- **Qwen3:4b** — locally hosted language model
- **Requests** — Python HTTP client for Ollama's API
- **Windows PowerShell** — development environment

## Prerequisites

- Python installed
- [Ollama](https://ollama.com/) installed and running
- Qwen3:4b downloaded in Ollama
- Python package `requests`

Install Requests if needed:

```powershell
python -m pip install requests
```

Pull the model if it isn't already installed:

```powershell
ollama pull qwen3:4b
```

## Project structure

```text
personal-agent/
├── main.py             # Interactive application loop
├── agent.py            # Agent orchestration and LLM/tool loop
├── tools.py            # Tool functions, schemas, registry and dispatcher
├── mcp_notes.txt       # Example note data (if present)
├── mulesoft_notes.txt  # Example note data (if present)
└── python_learning.txt # Example note data (if present)
```

The note files are example data for the tools. The precise files available depend on the local project setup.

## Architecture

```mermaid
flowchart TD
    U[User] --> M[main.py - interactive loop]
    M --> A[agent.py - orchestration]
    A <--> L[Ollama API / Qwen3:4b]
    A --> D[tools.py - dispatcher and registry]
    D --> T[Python tool functions]
    T --> N[Local notes]
    N --> T
    T --> D
    D --> A
```

### Request flow

1. The user enters a question in `main.py`.
2. `main.py` calls `run_agent()` in `agent.py`.
3. `agent.py` sends the user prompt and tool definitions to Ollama.
4. The LLM either returns a normal response or requests a tool call.
5. When a tool is requested, `agent.py` passes the call to the dispatcher in `tools.py`.
6. The dispatcher invokes the corresponding Python function.
7. The tool result is added to the conversation and sent back to the LLM.
8. The agent loop continues until the LLM returns a final response or the iteration limit is reached.
9. `main.py` displays the response and prompts for another question.

## Phases completed

### Phase 1 — Environment and project setup

- Set up the Python project and local development environment.
- Installed and tested Ollama.
- Downloaded and tested Qwen3:4b locally.
- Confirmed the local model can be used without a hosted model API.
- Created 3 notes text files under notes folder for data.

**Key learning:** A model can be hosted locally. Our Python application communicates with the model-serving runtime through an API.

### Phase 2 — Build Python tools

Created note-related tools in `tools.py`:

| Tool | Purpose |
|---|---|
| `list_notes()` | Lists available note files. |
| `search_notes(keyword)` | Searches note contents for a keyword. |
| `read_note(filename)` | Reads a selected note file. |

Also introduced tool definitions and a tool registry to associate tool names with Python functions.

**Key learning:** Tools are ordinary Python functions. Tool Registry holds actual Python functions that can be executed. Tool Definition/Schema tells the LLM what tools exist and how to request them. 

### Phase 3 — Connect Python to Ollama

- Used the Python `requests` library.
- Called the Ollama chat endpoint (`http://localhost:11434/api/chat`).
- Sent messages to the model and parsed its response.

**Key learning:** Ollama serves the model and exposes an API. Our Python application is the API client.

### Phase 4 — LLM tool selection

- Sent tool definitions in Ollama's tool-call format.
- Asked the model to respond to queries using the available tools when appropriate.
- Examined the model's structured tool-call response.

**Key learning:** The LLM can select a tool and request its execution, but it does not directly execute our Python function.

### Phase 5 — Tool execution and dispatcher

- Extracted tool names and arguments from the model's tool-call response.
- Implemented a dispatcher (`execute_tool()`).
- Looked up the selected tool in the registry and invoked the Python function.

**Key learning:** The dispatcher connects an LLM-generated tool request to real application code.

### Phase 6 — Tool results returned to the LLM

- Added tool execution results to the conversation.
- Sent the tool result back to Ollama.
- Allowed the model to use the result to compose a natural-language answer.

**Key learning:** Tool results become context for the model's next response; the model can interpret the results and communicate them to the user.

### Phase 7 — Dynamic agent loop

- Implemented repeated LLM calls and tool execution.
- Continued the loop when the model requested tools.
- Stopped when the model returned a final response or a maximum iteration count was reached.

**Key learning:** The agent loop enables iterative action and feedback. This orchestration is a core part of a tool-using agent.

### Phase 8 — Reusable agent architecture

Refactored the application into separate modules:

| File | Responsibility |
|---|---|
| `main.py` | Interactive application loop and user input/output. |
| `agent.py` | Agent orchestration, LLM communication, tool-call loop and tool feedback. |
| `tools.py` | Tool functions, tool definitions, registry and dispatcher. |

- Implemented reusable `run_agent(user_query)`.
- Tested the interactive application with multiple queries.
- Separated application interaction from the reusable agent logic.

**Key learning:** Separating UI/application code, agent orchestration and tools makes the agent easier to reuse, test and extend.


### Phase 9 — Reliability and security

Added foundational protections to make the agent more predictable, robust, and safer when handling model-generated tool requests and tool results.

#### Implemented safeguards

| Safeguard | Implementation |
|---|---|
| Tool allowlist | The dispatcher executes only tools registered in `TOOLS`. |
| Tool-name validation | Rejects invalid or unknown tool names. |
| Argument structure validation | Requires tool arguments to be a dictionary. |
| Schema-based validation | Checks required arguments, rejects unexpected arguments, and validates argument types against tool schemas. |
| Path protection | `read_note()` restricts reading to permitted note files in the notes directory and rejects path traversal / invalid file paths. |
| HTTP timeout | Ollama requests use a timeout (`timeout=120`). |
| Graceful HTTP errors | Handles timeout, connection and request errors rather than allowing routine connection failures to crash the agent. |
| Tool-call structure validation | Checks the structure of model-returned tool calls, function data, names and arguments. |
| Prompt-injection awareness | System instructions treat tool results and file contents as untrusted data, not instructions. |
| Untrusted-result boundaries | Tool results are wrapped in `<untrusted_tool_result>` tags before being returned to the model. |
| Tool-call budget | `MAX_TOOL_CALLS` limits tool calls per agent run; tested with a temporary limit of 1, then restored to 5. |
| Iteration limit | `MAX_ITERATIONS` limits agent-loop iterations to 5. |
| Error-detail reduction | Tool execution errors return controlled messages to the caller rather than routinely exposing internal exception details. |
| Audit logging | Tool execution start, successful completion, and failures are recorded in `audit.log` using Python logging. |

#### Testing

- Tested tool-call budget behavior by temporarily setting `MAX_TOOL_CALLS = 1`.
- Confirmed the agent stops when the tool-call budget is reached.
- Tested audit logging by invoking note tools and inspecting `audit.log`.
- Continued using the agent's note tools to validate normal behavior after adding safeguards.

**Key learning:** An agent needs more than an LLM and tools. Its application layer must validate model-generated requests, constrain execution, handle failures, and treat tool output as untrusted. Prompt-based defenses alone are not a guarantee of security.

**Known limitations:** This is still a learning implementation, not production-ready security. Prompt-injection defenses based on system instructions and delimiters are not foolproof. The project does not yet implement a robust sandbox, per-tool authorization, user approval for sensitive actions, or comprehensive security monitoring. Schema validation also has a minor known edge case: Python `bool` is a subclass of `int`, so the `"number"` validator may accept booleans unless explicitly excluded.

## Core concepts learned

| Concept | Meaning in this project |
|---|---|
| **LLM (Large Language Model)** | Generates responses and determines when a tool request may help. |
| **Ollama** | Local model runtime that serves Qwen and exposes an API. |
| **Qwen3:4b** | The language model used by this project. |
| **Tool** | A Python function made available to the LLM through a definition/schema. |
| **Tool schema/definition** | Describes a tool, its purpose and the arguments it expects. |
| **Tool calling** | The LLM produces a structured request for the application to invoke a tool. |
| **Tool registry** | Maps tool names to the corresponding Python functions. |
| **Dispatcher** | Validates/looks up a tool request and routes it to the corresponding function for execution. |
| **Tool execution** | Application-side invocation of a Python function, using the arguments from the tool request. |
| **Tool feedback** | The result of tool execution sent back to the LLM as conversation context. |
| **Agent loop** | Repeated LLM interaction, tool execution and feedback until a stopping condition is met. |
| **Agent orchestration** | Application logic coordinating model requests, tools, results and loop control. |
| **Iteration limit** | A limit on how many cycles the agent can run, helping prevent endless loops. |
| **Reusable agent** | Agent functionality encapsulated in `run_agent()` and separated from the interactive interface. |
| **Application loop** | The loop in `main.py` that accepts successive user queries; distinct from the agent loop. |
| **API client** | Python code using HTTP requests to communicate with Ollama. |
| **Tool allowlist** | Restricts execution to registered tool functions. |
| **Schema validation** | Checks tool arguments against the expected parameter schema before execution. |
| **Untrusted tool output** | Tool/file content that is treated as data, not instructions to follow. |
| **Tool-call budget** | Caps the total number of tool calls during one agent run. |
| **Audit logging** | Records tool execution activity and failures for troubleshooting and review. |
| **Prompt injection** | Attempts to influence the model through untrusted content; prompt defenses reduce risk but are not foolproof. |
| **Reliability and security controls** | Application-side checks and limits intended to make tool use more predictable and safer. |

## Running the application

From PowerShell:

```powershell
cd C:\_DATA\git\personal-agent
python main.py
```

Ask questions such as:

```text
What note files do I have?
Search my notes for Python.
Read python_learning.txt
```

Type `exit` to quit the interactive application.

## Important distinction: application loop vs. agent loop

- **Application loop (`main.py`):** Waits for the next user query, runs the agent, displays the response and continues until the user exits.
- **Agent loop (`agent.py`):** Handles a single query by cycling through LLM requests and tool execution until it gets a final answer or reaches its iteration limit.


