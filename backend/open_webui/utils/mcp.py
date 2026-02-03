import logging
import asyncio
from typing import Optional, List, Dict, Any
from mcp import ClientSession
from mcp.client.sse import sse_client

log = logging.getLogger(__name__)

async def get_mcp_server_data(url: str) -> Dict[str, Any]:
    try:
        # Connect to SSE endpoint
        async with sse_client(url) as streams:
            async with ClientSession(streams.read, streams.write) as session:
                await session.initialize()

                # List tools
                result = await session.list_tools()
                tools = result.tools

                # Convert tools to Open WebUI spec format
                specs = []
                for tool in tools:
                    specs.append({
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.inputSchema
                    })

                return {
                    "url": url,
                    "specs": specs,
                    "status": "connected"
                }
    except Exception as e:
        log.error(f"Failed to connect to MCP server {url}: {e}")
        # Return error state but preserve URL so it doesn't disappear
        return {
            "url": url,
            "specs": [],
            "status": "error",
            "error": str(e)
        }

async def get_mcp_servers_data(
    servers: List[Dict[str, Any]]
) -> List[Dict[str, Any]]:
    # Prepare list of enabled servers
    server_entries = []
    for idx, server in enumerate(servers):
        # Use .get("enable", True) default to True or False?
        # Typically config dict has "enable" key if UI provides it.
        # If not present, assume enabled? Or check logic in config.
        # existing TOOL_SERVERS checks server.get("config", {}).get("enable")
        # I'll stick to a simple structure first.

        # Determine URL
        url = server.get("url")
        if url:
             server_entries.append((idx, server, url))

    # Create async tasks to fetch data
    tasks = [get_mcp_server_data(url) for (_, _, url) in server_entries]

    if not tasks:
        return []

    # Execute tasks concurrently
    responses = await asyncio.gather(*tasks, return_exceptions=True)

    # Build final results with index and server metadata
    results = []
    for (idx, server, url), response in zip(server_entries, responses):
        if isinstance(response, Exception):
            log.error(f"Failed to connect to {url} MCP server: {response}")
            results.append({
                "idx": idx,
                "url": url,
                "specs": [],
                "status": "error",
                "error": str(response)
            })
            continue

        # Response is the dict returned by get_mcp_server_data
        response["idx"] = idx
        results.append(response)

    return results

async def execute_mcp_tool(
    url: str,
    name: str,
    params: Dict[str, Any]
) -> Any:
    try:
        async with sse_client(url) as streams:
            async with ClientSession(streams.read, streams.write) as session:
                await session.initialize()

                result = await session.call_tool(name, arguments=params)

                # Format result
                output = []
                if result.content:
                    for content in result.content:
                        if content.type == "text":
                            output.append(content.text)
                        elif content.type == "image":
                            output.append(f"[Image: {content.mimeType}]")
                        elif content.type == "resource":
                            output.append(f"[Resource: {content.uri}]")

                return "\n".join(output)

    except Exception as e:
        log.error(f"Error executing MCP tool {name}: {e}")
        return f"Error executing tool: {str(e)}"
