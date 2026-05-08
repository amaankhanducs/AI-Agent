"""MCP provider port — abstract interface for MCP server interactions."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class MCPTool:
    """A tool available from an MCP server.

    Attributes:
        name: The unique identifier for the tool.
        description: Human-readable description of what the tool does.
        input_schema: JSON schema defining the tool's input parameters.
    """

    name: str = ""
    description: str = ""
    input_schema: dict[str, Any] = field(default_factory=dict)


@dataclass
class MCPToolExecutionResult:
    """Result from executing an MCP tool.

    Attributes:
        success: Whether the execution was successful.
        result: The result data from the tool execution.
        error: Error message if execution failed.
        metadata: Additional metadata about the execution.
    """

    success: bool = False
    result: Any = None
    error: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class MCPServerConfig:
    """Configuration for connecting to an MCP server.

    Attributes:
        server_url: The URL of the MCP server.
        tenant_id: Optional tenant identifier for multi-tenant servers.
        headers: Additional HTTP headers for authentication.
    """

    server_url: str = ""
    tenant_id: str | None = None
    headers: dict[str, str] = field(default_factory=dict)


class IMCPProvider(ABC):
    """Contract for MCP server interactions.

    Implementations must handle MCP protocol communication,
    tool discovery, and tool execution.
    """

    @abstractmethod
    async def connect(self, config: MCPServerConfig) -> bool:
        """Connect to an MCP server.

        Args:
            config: Configuration for the MCP server connection.

        Returns:
            True if connection successful, False otherwise.

        Raises:
            ExternalServiceError: If connection fails.
        """
        ...

    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from the MCP server.

        Cleans up any active connections or resources.
        """
        ...

    @abstractmethod
    async def list_tools(self) -> list[MCPTool]:
        """List all available tools from the connected MCP server.

        Returns:
            List of available tools with their schemas.

        Raises:
            ExternalServiceError: If the MCP server request fails.
            ConnectionError: If not connected to an MCP server.
        """
        ...

    @abstractmethod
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
        ...

    @abstractmethod
    async def is_connected(self) -> bool:
        """Check if currently connected to an MCP server.

        Returns:
            True if connected, False otherwise.
        """
        ...
