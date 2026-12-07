# Phase 10 --- MCP Integration

This phase adds **Model Context Protocol (MCP)** support to the local AI
agent built in the AI Engineering learning project.

The goal was to let the agent discover tools exposed by an MCP server
and invoke those tools through an MCP client, while continuing to use
the local Ollama model for reasoning and tool selection.

## Learning environment

| Item | Details |
|---|---|
| Operating system | Windows / PowerShell |
| Project directory | `C:\_DATA\git\personal-agent` |
| Python | 3.13 |
| Package manager | `uv` |
| MCP SDK | `mcp==2.3.0` |
| Local LLM runtime | Ollama 0.40.18 |
| Model | `qwen3:4b` |
| Ollama chat endpoint | `http://localhost:11434/api/chat` |

## Architecture

``` text
User
 |
 v
mcp_agent.py  <------>  Ollama (qwen3:4b)
 |
 | MCP ClientSession
 v
mcp_server.py
 |
 v
tools.py
 |
 v
Local note files
```

### Component responsibilities

| Component | Responsibility |
|---|---|
| `mcp_agent.py` | Agent orchestration, interaction with Ollama, tool-call loop, validation, safety limits, and MCP client usage |
| Ollama (`qwen3:4b`) | Interprets the user request, selects tools, and produces the final response |
| MCP client | Communicates with the MCP server using `ClientSession` and the stdio transport |
| `mcp_server.py` | Exposes the Python functions as MCP tools |
| `tools.py` | Contains the actual note-management tool implementations |
| MCP Inspector | Used to inspect and test the MCP server and its tools |

The `mcp_agent.py` file contains both the agent orchestration logic and
the MCP client functionality. The agent and client are different
responsibilities, even though they are used together in this file.

## Project files

The main files used during this phase are:

``` text
personal-agent/
├── agent.py             # Original non-MCP agent; kept separate
├── mcp_agent.py         # MCP-enabled AI agent
├── mcp_client.py        # Standalone MCP client test
├── mcp_server.py        # MCP server
├── tools.py             # Python tool implementations
└── notes/
   ├── mcp_notes.txt
   ├── mulesoft_notes.txt
   ├── python_learning.txt
   └── injection_test.txt
```

`agent.py` is the original non-MCP agent and was intentionally kept
separate from the MCP implementation.

## MCP tools

The MCP server exposes these tools:

| Tool | Input | Purpose |
|---|---|---|
| `list_notes` | No arguments | Lists the available note files |
| `search_notes` | `keyword` (string) | Searches note files for a keyword and returns matching lines |
| `read_note` | `filename` (string) | Reads the contents of a specified note file |

## Concepts learned

### 1. Model Context Protocol

MCP stands for **Model Context Protocol**. It provides a standard way
for an AI application to communicate with external tools and data
sources through MCP clients and servers.

### 2. Agent, client, server, and tool

-   **Agent:** Coordinates the task, decides what needs to happen, and
    manages the tool-use workflow.
-   **MCP client:** Connects to an MCP server and sends requests to it.
-   **MCP server:** Makes tools available through the MCP protocol and
    handles tool requests.
-   **Tool:** Performs the actual operation, such as searching or
    reading a note.

### 3. MCP server and tool discovery

The MCP server exposes the Python functions as tools. The client can
discover the tools and their input schemas at runtime using
`session.list_tools()`.

The discovered MCP tool definitions are converted into the tool format
expected by Ollama. This avoids manually maintaining a separate Ollama
tool definition for every MCP tool.

### 4. MCP client communication

The client uses the stdio transport and an MCP `ClientSession` to
communicate with the server. The session is initialized before tool
discovery or execution.

A tool can be invoked through the session, for example:

``` python
result = await session.call_tool(
    "search_notes",
    {"keyword": "MuleSoft"}
)
```

### 5. Agent tool-calling loop

The agent follows this general workflow:

1.  Receive the user's request.
2.  Send the request and available tool definitions to Ollama.
3.  Receive Ollama's response.
4.  If Ollama requests a tool, validate the tool name and arguments.
5.  Execute the tool through the MCP client.
6.  Send the tool result back to Ollama.
7.  Allow Ollama to request another tool if needed.
8.  Continue until Ollama returns a final answer or a safety limit is
    reached.

### 6. Sequential and AI-selected multiple tool calls

Two kinds of multiple-call tests were completed:

-   **Direct sequential test:** Python called `search_notes` and then
    `read_note` using the same MCP session.
-   **AI-selected test:** Ollama independently selected `search_notes`,
    used its result to identify the note file, then selected
    `read_note`. It used the returned note content to produce a summary.

### 7. Validation and safety controls

The agent includes checks for:

-   Unknown tool names.
-   Missing required arguments.
-   Unexpected arguments.
-   Incorrect argument data types.
-   MCP tool execution errors.
-   Maximum number of tool calls.
-   Maximum number of agent-loop iterations.

The tool result message also includes the corresponding `tool_call_id`
from the Ollama tool call.

## Configuration

The safety limits used in the completed tests were restored to:

``` python
MAX_ITERATIONS = 5
MAX_TOOL_CALLS = 3
```

-   `MAX_ITERATIONS` limits how many times the agent loop can
    communicate with Ollama.
-   `MAX_TOOL_CALLS` limits how many MCP tool executions the agent can
    perform during a run.

These limits serve different purposes. The iteration limit can be
reached even when the tool-call limit has not been reached.

## Running the MCP server and tests

Run the MCP Inspector to inspect and test the server:

``` powershell
uv run mcp dev mcp_server.py
```

Run the standalone MCP client test:

``` powershell
uv run python mcp_client.py
```

Run the MCP-enabled agent:

``` powershell
uv run python mcp_agent.py
```

The current `mcp_agent.py` entry point uses a test request that asks the
agent to find the MuleSoft note, read it, and summarize it.

## Verification completed

The following tests were completed successfully during Phase 10.7:

| Test | Result |
|---|---|
| MCP server tested with MCP Inspector | Passed |
| MCP client connected and initialized | Passed |
| MCP tool discovery | Passed |
| MCP tool execution | Passed |
| Two sequential calls using one MCP session | Passed |
| Ollama independently selected two tools in sequence | Passed |
| Missing required argument validation | Passed |
| Unexpected argument validation | Passed |
| Incorrect argument type validation | Passed |
| Unknown tool detection | Implemented and detection checked |
| Maximum tool-call limit | Passed |
| Maximum agent-iteration limit | Passed |
| End-to-end search, read, and summarize workflow | Passed |

## Current status

**Completed:** Phase 10.1 through Phase 10.7, including the final
end-to-end regression test.

The working MCP implementation is in `mcp_agent.py`, `mcp_client.py`,
`mcp_server.py`, and `tools.py`. The original non-MCP `agent.py` remains
separate and unchanged.

## Proposed next work

The next planned milestone is **Phase 10.8 --- Understand and improve
the MCP agent architecture**.

Proposed topics include:

1.  Trace the complete execution flow through `mcp_agent.py`.
2.  Understand how `ClientSession` maintains communication.
3.  Understand how `stdio_client` starts and communicates with the
    server process.
4.  Review how MCP tool schemas are converted into Ollama tool
    definitions.
5.  Review the responsibilities of each project file.
6.  Identify duplicated or unnecessary code.
7.  Improve the architecture incrementally while keeping the working
    agent functional.

Further planned work may include deeper security and permission
controls, stronger error recovery, and connecting additional MCP
servers. These topics have not yet been completed as part of Phase 10.7.

------------------------------------------------------------------------

## Learning approach

Continue the project incrementally:

-   Explain what a component does, why it is needed, and where it fits
    before changing code.
-   Make one small change or test at a time.
-   Run the relevant test before moving to the next step.
-   Preserve the working MCP implementation.
-   Keep the original non-MCP `agent.py` unchanged.
