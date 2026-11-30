# Concept learned: Build MCP Server.
# MCP SDK automatically derives the tool's input schema from the Python function signature and its description. 
# We don't manually write a JSON schema for this MCP tool.
from mcp.server.mcpserver import MCPServer
from tools import list_notes as list_local_notes
from tools import search_notes as search_local_notes
from tools import read_note as read_local_note

server = MCPServer("Personal Notes Server") #Creates our MCP server instance


@server.tool() #Registers the function as an MCP tool
def list_notes() -> list[str]:
    """List the names of available notes.""" #Tool description that helps the AI understand what the tool does
    return list_local_notes()

@server.tool()
def search_notes(keyword: str) -> list[str]:
    """Search text files for a keyword and return matching lines."""
    return search_local_notes(keyword)

@server.tool()
def read_note(filename: str) -> str:
    """Read the contents of a specific note file."""
    return read_local_note(filename)

if __name__ == "__main__": #Runs this block only when the file is executed directly
    server.run() #Starts the MCP server using its default run configuration