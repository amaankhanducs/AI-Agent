"""MCP routes — MCP server connection and tool management endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from ai_agent.api.deps import get_current_user, get_mcp_service
from ai_agent.api.schemas.mcp_schemas import (
    MCPConnectRequest,
    MCPConnectResponse,
    MCPConnectionStatusResponse,
    MCPDisconnectResponse,
    MCPExecuteToolRequest,
    MCPExecuteToolResponse,
    MCPListToolsResponse,
    MCPToolSchema,
)
from ai_agent.application.mcp_service import MCPService
from ai_agent.domain.entities import UserEntity
from ai_agent.domain.exceptions import ExternalServiceError, NotFoundError, ValidationError

router = APIRouter(prefix="/mcp", tags=["mcp"])


@router.post("/connect", response_model=MCPConnectResponse)
async def connect_to_mcp_server(
    body: MCPConnectRequest,
    _current_user: UserEntity = Depends(get_current_user),
    service: MCPService = Depends(get_mcp_service),
) -> MCPConnectResponse:
    """Connect to an MCP server.

    Establishes a connection to the specified MCP server URL.
    Optionally supports tenant-specific connections and custom headers.
    """
    try:
        success = await service.connect_to_server(
            server_url=body.server_url,
            tenant_id=body.tenant_id,
            headers=body.headers,
        )

        if success:
            return MCPConnectResponse(
                success=True,
                message="Successfully connected to MCP server",
                server_url=body.server_url,
            )
        else:
            return MCPConnectResponse(
                success=False,
                message="Failed to connect to MCP server",
                server_url=body.server_url,
            )

    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except ExternalServiceError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"MCP server connection failed: {e}",
        ) from e


@router.delete("/disconnect", response_model=MCPDisconnectResponse)
async def disconnect_from_mcp_server(
    _current_user: UserEntity = Depends(get_current_user),
    service: MCPService = Depends(get_mcp_service),
) -> MCPDisconnectResponse:
    """Disconnect from the current MCP server.

    Closes the active MCP server connection and cleans up resources.
    """
    try:
        await service.disconnect_from_server()
        return MCPDisconnectResponse(
            success=True,
            message="Successfully disconnected from MCP server",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to disconnect: {e}",
        ) from e


@router.get("/status", response_model=MCPConnectionStatusResponse)
async def get_connection_status(
    _current_user: UserEntity = Depends(get_current_user),
    service: MCPService = Depends(get_mcp_service),
) -> MCPConnectionStatusResponse:
    """Check MCP server connection status.

    Returns whether the service is currently connected to an MCP server.
    """
    connected = await service.get_connection_status()
    
    return MCPConnectionStatusResponse(
        connected=connected,
        message="Connected to MCP server" if connected else "Not connected to MCP server",
    )


@router.get("/tools", response_model=MCPListToolsResponse)
async def list_mcp_tools(
    _current_user: UserEntity = Depends(get_current_user),
    service: MCPService = Depends(get_mcp_service),
) -> MCPListToolsResponse:
    """List all available tools from the connected MCP server.

    Returns the list of tools with their names, descriptions, and input schemas.
    Requires an active MCP server connection.
    """
    try:
        tools = await service.get_available_tools()
        
        tool_schemas = [
            MCPToolSchema(
                name=tool.name,
                description=tool.description,
                input_schema=tool.input_schema,
            )
            for tool in tools
        ]
        
        return MCPListToolsResponse(
            tools=tool_schemas,
            count=len(tool_schemas),
        )

    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except ExternalServiceError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to fetch tools: {e}",
        ) from e


@router.post("/execute", response_model=MCPExecuteToolResponse)
async def execute_mcp_tool(
    body: MCPExecuteToolRequest,
    _current_user: UserEntity = Depends(get_current_user),
    service: MCPService = Depends(get_mcp_service),
) -> MCPExecuteToolResponse:
    """Execute a tool on the connected MCP server.

    Executes the specified tool with the provided arguments.
    Returns the execution result or error information.
    Requires an active MCP server connection.
    """
    try:
        result = await service.execute_tool(
            tool_name=body.tool_name,
            arguments=body.arguments,
        )
        
        return MCPExecuteToolResponse(
            success=result.success,
            result=result.result,
            error=result.error,
            metadata=result.metadata,
        )

    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except ExternalServiceError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Tool execution failed: {e}",
        ) from e


@router.get("/tools/{tool_name}", response_model=MCPToolSchema)
async def get_mcp_tool(
    tool_name: str,
    _current_user: UserEntity = Depends(get_current_user),
    service: MCPService = Depends(get_mcp_service),
) -> MCPToolSchema:
    """Get details of a specific MCP tool by name.

    Returns the tool's schema including name, description, and input parameters.
    Requires an active MCP server connection.
    """
    try:
        tool = await service.get_tool_by_name(tool_name)
        
        return MCPToolSchema(
            name=tool.name,
            description=tool.description,
            input_schema=tool.input_schema,
        )

    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        ) from e
    except ConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e
    except ExternalServiceError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Failed to fetch tool: {e}",
        ) from e
