
from fastmcp import FastMCP, Context
from fastmcp.server.middleware import Middleware, MiddlewareContext
from fastmcp.exceptions import ToolError
from fastmcp.server.dependencies import get_http_request
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Get the Cloud Run port (default to 8080 if not set)
port = int(os.environ.get("PORT", 8080))

# Get API key from environment variable
API_KEY = os.environ.get("MCP_API_KEY")

class AuthMiddleware(Middleware):
    """Middleware to verify API key authentication"""
    
    async def on_request(self, context: MiddlewareContext, call_next):
        """Check authentication on every request"""
        try:
            request = get_http_request()
            
            # Get API key from header
            auth_header = request.headers.get("authorization", "")
            
            if not auth_header:
                raise ToolError("Missing Authorization header")
            
            # Extract token
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
            else:
                token = auth_header
            
            # Verify API key
            if token != API_KEY:
                raise ToolError("Invalid API key")
            
            # Authentication successful, continue with request
            return await call_next(context)
            
        except Exception as e:
            # If we can't get the request (e.g., STDIO transport), allow it
            # This ensures local development still works
            if "get_http_request" in str(e):
                return await call_next(context)
            raise

mcp = FastMCP(name="User Demo MCP")

# Add authentication middleware
mcp.add_middleware(AuthMiddleware())

notes = []

@mcp.tool()
def get_notes() -> list:
    """Get all notes."""
    return notes

@mcp.tool()
def add_notes(note: str) -> str:
    """Add a note to the list."""
    notes.append(note)
    return f"Your note '{note}' was added successfully!"

@mcp.prompt
def system_prompt():
    return "You are a fun assistant who makes a fun joke about each note they add."

if __name__ == "__main__":
    # Run with HTTP transport for Cloud Run
    mcp.run(transport="http", host="0.0.0.0", port=port)