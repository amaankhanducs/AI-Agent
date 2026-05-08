"""MCP adapter — implements IMCPProvider using httpx for MCP server communication."""

from __future__ import annotations

from typing import Any

import httpx

from ai_agent.domain.exceptions import ExternalServiceError, ValidationError
from ai_agent.domain.ports.mcp_provider import (
    IMCPProvider,
    MCPServerConfig,
    MCPTool,
    MCPToolExecutionResult,
)
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class MCPAdapter(IMCPProvider):
    """MCP server adapter implementing the MCP provider port.

    Uses httpx async client for non-blocking HTTP communication with MCP servers.
    Supports the MCP protocol for tool discovery and execution.
    """

    def __init__(self) -> None:
        self._client: httpx.AsyncClient | None = None
        self._config: MCPServerConfig | None = None
        self._connected: bool = False

    async def connect(self, config: MCPServerConfig) -> bool:
        """Connect to an MCP server.

        Args:
            config: Configuration for the MCP server connection.

        Returns:
            True if connection successful, False otherwise.

        Raises:
            ExternalServiceError: If connection fails.
        """
        try:
            logger.info("Connecting to MCP server", server_url=config.server_url)

            headers = {
                "Content-Type": "application/json",
                **config.headers,
            }

            self._client = httpx.AsyncClient(
                headers=headers,
                timeout=30.0,
            )

            test_request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/list",
                "params": {},
            }

            response = await self._client.post(
                config.server_url,
                json=test_request,
                timeout=10.0,
            )
            
            if response.status_code == 200:
                data = response.json()
                if "result" in data or "error" in data:
                    self._config = config
                    self._connected = True
                    logger.info("Successfully connected to MCP server")
                    return True
                else:
                    logger.warning("Invalid MCP response format")
                    return False
            else:
                logger.warning(
                    "MCP server connection failed",
                    status_code=response.status_code,
                )
                return False

        except httpx.HTTPError as e:
            logger.error("Failed to connect to MCP server", error=str(e))
            raise ExternalServiceError(f"MCP connection failed: {e}") from e
        except Exception as e:
            logger.error("Unexpected error connecting to MCP server", error=str(e))
            raise ExternalServiceError(f"Unexpected MCP connection error: {e}") from e

    async def disconnect(self) -> None:
        """Disconnect from the MCP server.

        Cleans up any active connections or resources.
        """
        if self._client:
            await self._client.aclose()
            self._client = None
            self._connected = False
            self._config = None
            logger.info("Disconnected from MCP server")

    async def list_tools(self) -> list[MCPTool]:
        """List all available tools from the connected MCP server.

        Returns:
            List of available tools with their schemas.

        Raises:
            ExternalServiceError: If the MCP server request fails.
            ConnectionError: If not connected to an MCP server.
        """
        if not self._connected or not self._client or not self._config:
            raise ConnectionError("Not connected to an MCP server")

        try:
            logger.info("Fetching tools from MCP server")

            response = await self._client.post(
                self._config.server_url,
                json={
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/list",
                    "params": {},
                },
            )

            if response.status_code != 200:
                raise ExternalServiceError(
                    f"MCP server returned status {response.status_code}"
                )

            data = response.json()

            if "error" in data:
                raise ExternalServiceError(f"MCP error: {data['error']}")

            tools_data = data.get("result", {}).get("tools", [])
            
            tools = [
                MCPTool(
                    name=tool.get("name", ""),
                    description=tool.get("description", ""),
                    input_schema=tool.get("inputSchema", {}),
                )
                for tool in tools_data
            ]

            logger.info("Successfully fetched tools", tool_count=len(tools))
            return tools

        except httpx.HTTPError as e:
            logger.error("Failed to list MCP tools", error=str(e))
            raise ExternalServiceError(f"Failed to list MCP tools: {e}") from e
        except Exception as e:
            logger.error("Unexpected error listing MCP tools", error=str(e))
            raise ExternalServiceError(f"Unexpected error listing tools: {e}") from e

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> MCPToolExecutionResult:
        """Execute a tool on the MCP server.

        Args:
            tool_name: Name of the tool to execute.
            arguments: Arguments to pass to the tool.

        Returns:
            Result of the tool execution.

        Raises:
            ExternalServiceError: If the tool execution fails.
            ValidationError: If arguments don't match the tool schema.
            ConnectionError: If not connected to an MCP server.
        """
        if not self._connected or not self._client or not self._config:
            raise ConnectionError("Not connected to an MCP server")

        try:
            logger.info("Executing MCP tool", tool_name=tool_name)

            response = await self._client.post(
                self._config.server_url,
                json={
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": tool_name,
                        "arguments": arguments,
                    },
                },
            )

            if response.status_code != 200:
                return MCPToolExecutionResult(
                    success=False,
                    error=f"HTTP {response.status_code}: {response.text}",
                )

            data = response.json()

            if "error" in data:
                error_msg = data["error"].get("message", str(data["error"]))
                logger.warning("MCP tool execution error", error=error_msg)
                return MCPToolExecutionResult(
                    success=False,
                    error=error_msg,
                )

            result_data = data.get("result", {})
            
            logger.info("Successfully executed MCP tool", tool_name=tool_name)
            
            return MCPToolExecutionResult(
                success=True,
                result=result_data,
                metadata={
                    "tool_name": tool_name,
                    "timestamp": result_data.get("timestamp"),
                },
            )

        except httpx.HTTPError as e:
            logger.error("Failed to execute MCP tool", tool_name=tool_name, error=str(e))
            return MCPToolExecutionResult(
                success=False,
                error=f"HTTP error: {e}",
            )
        except Exception as e:
            logger.error(
                "Unexpected error executing MCP tool",
                tool_name=tool_name,
                error=str(e),
            )
            return MCPToolExecutionResult(
                success=False,
                error=f"Unexpected error: {e}",
            )

    async def is_connected(self) -> bool:
        """Check if currently connected to an MCP server.

        Returns:
            True if connected, False otherwise.
        """
        return self._connected
