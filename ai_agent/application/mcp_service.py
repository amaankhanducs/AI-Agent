"""MCP service — handles MCP server connection and tool management."""

from __future__ import annotations

from typing import Any

from ai_agent.domain.exceptions import NotFoundError, ValidationError
from ai_agent.domain.ports.mcp_provider import (
    IMCPProvider,
    MCPServerConfig,
    MCPTool,
    MCPToolExecutionResult,
)
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class MCPService:
    """Application service for MCP server management.

    Handles MCP server connections, tool discovery, and tool execution.
    Manages the lifecycle of MCP connections for agents.

    Args:
        mcp_provider: MCP provider port implementation.
    """

    def __init__(self, mcp_provider: IMCPProvider) -> None:
        self._mcp_provider = mcp_provider

    async def connect_to_server(
        self,
        server_url: str,
        tenant_id: str | None = None,
        headers: dict[str, str] | None = None,
    ) -> bool:
        """Connect to an MCP server.

        Args:
            server_url: The URL of the MCP server.
            tenant_id: Optional tenant identifier for multi-tenant servers.
            headers: Additional HTTP headers for authentication.

        Returns:
            True if connection successful, False otherwise.

        Raises:
            ValidationError: If server_url is invalid.
            ExternalServiceError: If connection fails.
        """
        if not server_url:
            raise ValidationError("Server URL is required")

        if not server_url.startswith(("http://", "https://")):
            raise ValidationError("Server URL must start with http:// or https://")

        logger.info("Connecting to MCP server", server_url=server_url)

        config = MCPServerConfig(
            server_url=server_url,
            tenant_id=tenant_id,
            headers=headers or {},
        )

        success = await self._mcp_provider.connect(config)

        if success:
            logger.info("Successfully connected to MCP server")
        else:
            logger.warning("Failed to connect to MCP server")

        return success

    async def disconnect_from_server(self) -> None:
        """Disconnect from the current MCP server.

        Cleans up any active connections.
        """
        logger.info("Disconnecting from MCP server")
        await self._mcp_provider.disconnect()

    async def get_available_tools(self) -> list[MCPTool]:
        """Get list of all available tools from the connected MCP server.

        Returns:
            List of available tools with their schemas.

        Raises:
            ConnectionError: If not connected to an MCP server.
            ExternalServiceError: If the request fails.
        """
        logger.info("Fetching available tools from MCP server")
        
        is_connected = await self._mcp_provider.is_connected()
        if not is_connected:
            raise ConnectionError("Not connected to an MCP server. Please connect first.")

        tools = await self._mcp_provider.list_tools()
        
        logger.info("Retrieved tools from MCP server", tool_count=len(tools))
        return tools

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ) -> MCPToolExecutionResult:
        """Execute a tool on the connected MCP server.

        Args:
            tool_name: Name of the tool to execute.
            arguments: Arguments to pass to the tool.

        Returns:
            Result of the tool execution.

        Raises:
            ValidationError: If tool_name is empty or arguments are invalid.
            ConnectionError: If not connected to an MCP server.
            ExternalServiceError: If execution fails.
        """
        if not tool_name:
            raise ValidationError("Tool name is required")

        if arguments is None:
            arguments = {}

        logger.info("Executing MCP tool", tool_name=tool_name)

        is_connected = await self._mcp_provider.is_connected()
        if not is_connected:
            raise ConnectionError("Not connected to an MCP server. Please connect first.")

        result = await self._mcp_provider.execute_tool(tool_name, arguments)

        if result.success:
            logger.info("Tool executed successfully", tool_name=tool_name)
        else:
            logger.warning(
                "Tool execution failed",
                tool_name=tool_name,
                error=result.error,
            )

        return result

    async def get_connection_status(self) -> bool:
        """Check if currently connected to an MCP server.

        Returns:
            True if connected, False otherwise.
        """
        return await self._mcp_provider.is_connected()

    async def get_tool_by_name(self, tool_name: str) -> MCPTool:
        """Get a specific tool by name from the connected MCP server.

        Args:
            tool_name: Name of the tool to retrieve.

        Returns:
            The requested tool with its schema.

        Raises:
            NotFoundError: If the tool is not found.
            ConnectionError: If not connected to an MCP server.
        """
        tools = await self.get_available_tools()

        for tool in tools:
            if tool.name == tool_name:
                return tool

        raise NotFoundError(f"Tool '{tool_name}' not found on MCP server")
