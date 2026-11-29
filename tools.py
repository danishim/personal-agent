# Phase2. Build Python tools
# Concept learned: Tools are ordinary Python functions. An LLM does not inherently execute these functions; our application exposes them.
from pathlib import Path
import logging

logging.basicConfig(
    filename="audit.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# Define the permitted notes directory
NOTES_DIR = Path(__file__).parent / "notes"


def list_notes():
    """List all text files in the permitted notes folder."""

    files = sorted(
        file.name
        for file in NOTES_DIR.iterdir()
        if file.is_file() and file.suffix.lower() == ".txt"
    )

    return files


def search_notes(keyword):
    """Search text files for a given keyword."""

    results = []

    for file in NOTES_DIR.iterdir():
        if file.is_file() and file.suffix.lower() == ".txt":

            content = file.read_text(encoding="utf-8")

            for line in content.splitlines():
                if keyword.lower() in line.lower():
                    results.append(f"{file.name}: {line.strip()}")

    return results

def read_note(filename):
    """Read the contents of a specific note."""

    # Only allow a simple filename, not a path
    if Path(filename).name != filename:
        return "Error: Invalid filename."

    # Only allow text files
    if not filename.lower().endswith(".txt"):
        return "Error: Only .txt files are allowed."

    # Resolve the full path
    note_path = (NOTES_DIR / filename).resolve()

    # Ensure the file stays inside the permitted notes folder
    if note_path.parent != NOTES_DIR.resolve():
        return "Error: Access outside the notes folder is not allowed."

    # Ensure the file exists
    if not note_path.is_file():
        return "Error: Note not found."

    # Read the file contents
    content = note_path.read_text(encoding="utf-8")

    return content

# Tool registry. Holds actual Python functions that can be executed. So far, we have three Python functions. 
# But our future AI Agent needs a convenient way to identify and execute whichever tool the LLM requests.
TOOLS = {
    "list_notes": list_notes,
    "search_notes": search_notes,
    "read_note": read_note
}

# Tool schema.	Tells the LLM what tools exist and how to request them
TOOL_DEFINITIONS = [
    {
        "name": "list_notes",
        "description": "List all available note files.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "search_notes",
        "description": "Search all notes for a keyword and return matching lines.",
        "parameters": {
            "type": "object",
            "properties": {
                "keyword": {
                    "type": "string",
                    "description": "The keyword to search for."
                }
            },
            "required": ["keyword"]
        }
    },
    {
        "name": "read_note",
        "description": "Read the complete contents of a specific note file.",
        "parameters": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "The name of the note file to read."
                }
            },
            "required": ["filename"]
        }
    }
]

# A tool dispatcher is the Python code that receives a tool name and its arguments, 
# finds the corresponding function in the registry, and executes it.
# The LLM makes the decision. Python executes the action. The dispatcher connects the two.
def execute_tool(tool_name, arguments):
    """Safely execute a registered tool with schema validation."""

    # Validate tool name
    if not isinstance(tool_name, str):
        return "Error: Invalid tool name."

    if tool_name not in TOOLS:
        return "Error: Unknown tool."

    # Validate arguments structure
    if not isinstance(arguments, dict):
        return "Error: Arguments must be a dictionary."

    # Find tool definition
    tool_definition = next(
        (tool for tool in TOOL_DEFINITIONS
         if tool["name"] == tool_name),
        None
    )

    if tool_definition is None:
        return "Error: Tool definition not found."

    parameters = tool_definition["parameters"]
    properties = parameters.get("properties", {})
    required = parameters.get("required", [])

    # Reject unexpected arguments
    unexpected = set(arguments) - set(properties)

    if unexpected:
        return f"Error: Unexpected arguments: {unexpected}"

    # Check required arguments
    missing = set(required) - set(arguments)

    if missing:
        return f"Error: Missing required arguments: {missing}"

    # Validate argument types
    type_mapping = {
        "string": str,
        "integer": int,
        "number": (int, float),
        "boolean": bool,
        "object": dict,
        "array": list
    }

    for name, value in arguments.items():
        expected_type = properties[name].get("type")
        python_type = type_mapping.get(expected_type)

        if python_type and not isinstance(value, python_type):
            # Prevent bool from being accepted as integer
            if expected_type == "integer" and isinstance(value, bool):
                return f"Error: Invalid type for argument '{name}'."

            return f"Error: Invalid type for argument '{name}'."

        # Execute tool
        tool_function = TOOLS[tool_name]

        logging.info("Tool execution started: %s", tool_name)

        try:
            result = tool_function(**arguments)
            logging.info("Tool execution completed: %s", tool_name)
            return result

        except TypeError:
            logging.warning("Invalid arguments during execution: %s", tool_name)
            return "Error: Invalid arguments for tool."

        except Exception as e:
            logging.exception("Tool execution failed: %s", tool_name)
            print(f"[INTERNAL ERROR] {tool_name}: {e}")
            return "Error: Tool execution failed."

if __name__ == "__main__":
    # print("Available notes:")
    # print(list_notes())

    # print("\nSearch results for MCP:")
    # print(search_notes("MCP"))

    # print("\nFull contents of MCP notes:")
    # print(read_note("mcp_notes.txt"))

    # print("\nAvailable tool names:")
    # print(list(TOOLS.keys()))

    # print("\nCalling search_notes through registry:")
    # print(TOOLS["search_notes"]("MCP"))

    # print("\nDispatcher test - list_notes:")
    # print(execute_tool("list_notes", {}))

    # print("\nDispatcher test - search_notes:")
    # print(execute_tool("search_notes", {"keyword": "MCP"}))

    # print("\nDispatcher test - read_note:")
    # print(execute_tool("read_note", {"filename": "mcp_notes.txt"}))

    # print("\nDispatcher test - unknown tool:")
    # print(execute_tool("unknown_tool", {}))

    print("\nTool definitions:")
    print(TOOL_DEFINITIONS)