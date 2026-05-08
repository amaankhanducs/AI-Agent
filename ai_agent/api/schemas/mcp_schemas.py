"""MCP API schemas — request/response DTOs for MCP endpoints."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class MCPConnectRequest(BaseModel):
    """Request body for connecting to an MCP server."""

    server_url: str = Field(..., description="URL of the MCP server")
    tenant_id: str | None = Field(None, description="Optional tenant identifier")
    headers: dict[str, str] | None = Field(
        None,
        description="Additional HTTP headers for authentication",
    )


class MCPConnectResponse(BaseModel):
    """Response for MCP server connection."""

    success: bool = Field(..., description="Whether connection was successful")
    message: str = Field(..., description="Status message")
    server_url: str = Field(..., description="Connected server URL")


class MCPToolSchema(BaseModel):
    """Schema for an MCP tool."""

    name: str = Field(..., description="Tool name")
    description: str = Field(..., description="Tool description")
    input_schema: dict[str, Any] = Field(
        ...,
        description="JSON schema for tool input parameters",
    )


class MCPListToolsResponse(BaseModel):
    """Response containing list of available MCP tools."""

    tools: list[MCPToolSchema] = Field(..., description="List of available tools")
    count: int = Field(..., description="Total number of tools")


class MCPExecuteToolRequest(BaseModel):
    """Request body for executing an MCP tool."""

    tool_name: str = Field(..., description="Name of the tool to execute")
    arguments: dict[str, Any] = Field(
        default_factory=dict,
        description="Arguments to pass to the tool",
    )


class MCPExecuteToolResponse(BaseModel):
    """Response from MCP tool execution."""

    success: bool = Field(..., description="Whether execution was successful")
    result: Any = Field(None, description="Result data from tool execution")
    error: str | None = Field(None, description="Error message if execution failed")
    metadata: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional metadata about the execution",
    )


class MCPConnectionStatusResponse(BaseModel):
    """Response for MCP connection status check."""

    connected: bool = Field(..., description="Whether currently connected to MCP server")
    message: str = Field(..., description="Status message")


class MCPDisconnectResponse(BaseModel):
    """Response for MCP server disconnection."""

    success: bool = Field(..., description="Whether disconnection was successful")
    message: str = Field(..., description="Status message")
