import { api } from "@/lib/api-client";
import type {
    MCPConnectRequest,
    MCPConnectResponse,
    MCPConnectionStatusResponse,
    MCPDisconnectResponse,
    MCPExecuteToolRequest,
    MCPExecuteToolResponse,
    MCPListToolsResponse,
    MCPTool,
} from "@/lib/types";

export const mcpApi = {
    connect: (data: MCPConnectRequest) =>
        api.post<MCPConnectResponse>("/mcp/connect", data),

    disconnect: () =>
        api.delete<MCPDisconnectResponse>("/mcp/disconnect"),

    getStatus: () =>
        api.get<MCPConnectionStatusResponse>("/mcp/status"),

    listTools: () =>
        api.get<MCPListToolsResponse>("/mcp/tools"),

    getTool: (toolName: string) =>
        api.get<MCPTool>(`/mcp/tools/${toolName}`),

    executeTool: (data: MCPExecuteToolRequest) =>
        api.post<MCPExecuteToolResponse>("/mcp/execute", data),
};
