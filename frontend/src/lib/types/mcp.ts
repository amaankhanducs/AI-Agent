export interface MCPConnectRequest {
    server_url: string;
    tenant_id?: string | null;
    headers?: Record<string, string> | null;
}

export interface MCPConnectResponse {
    success: boolean;
    message: string;
    server_url: string;
}

export interface MCPConnectionStatusResponse {
    connected: boolean;
    message: string;
}

export interface MCPDisconnectResponse {
    success: boolean;
    message: string;
}

export interface MCPTool {
    name: string;
    description: string;
    input_schema: {
        type: string;
        properties: Record<string, any>;
        required?: string[];
    };
}

export interface MCPListToolsResponse {
    tools: MCPTool[];
    count: number;
}

export interface MCPExecuteToolRequest {
    tool_name: string;
    arguments: Record<string, any>;
}

export interface MCPExecuteToolResponse {
    success: boolean;
    result: any;
    error?: string | null;
    metadata: Record<string, any>;
}
