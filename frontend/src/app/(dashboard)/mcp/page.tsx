"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { 
    Plug, 
    Unplug, 
    Wrench, 
    Play, 
    CheckCircle, 
    XCircle,
    Loader2,
    Code,
    AlertCircle
} from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import { Modal } from "@/components/ui/modal";
import { Skeleton, EmptyState } from "@/components/ui/skeleton";
import { useUIStore } from "@/lib/stores/ui-store";
import { mcpApi } from "@/lib/api/mcp";
import type { MCPTool } from "@/lib/types";

export default function MCPPage() {
    const { addToast } = useUIStore();
    const queryClient = useQueryClient();

    const [showConnect, setShowConnect] = useState(false);
    const [showExecute, setShowExecute] = useState(false);
    const [selectedTool, setSelectedTool] = useState<MCPTool | null>(null);
    const [executionArgs, setExecutionArgs] = useState("{}");
    const [executionResult, setExecutionResult] = useState<any>(null);

    const [connectForm, setConnectForm] = useState({
        server_url: "",
        tenant_id: "",
    });

    const { data: status, isLoading: statusLoading } = useQuery({
        queryKey: ["mcp-status"],
        queryFn: () => mcpApi.getStatus(),
        refetchInterval: 5000,
    });

    const { data: toolsData, isLoading: toolsLoading } = useQuery({
        queryKey: ["mcp-tools"],
        queryFn: () => mcpApi.listTools(),
        enabled: status?.connected === true,
    });

    const connectMutation = useMutation({
        mutationFn: mcpApi.connect,
        onSuccess: (data) => {
            if (data.success) {
                addToast("success", "Connected to MCP server successfully!");
                setShowConnect(false);
                queryClient.invalidateQueries({ queryKey: ["mcp-status"] });
                queryClient.invalidateQueries({ queryKey: ["mcp-tools"] });
            } else {
                addToast("error", data.message || "Failed to connect");
            }
        },
        onError: (error: any) => {
            addToast("error", error.message || "Connection failed");
        },
    });

    const disconnectMutation = useMutation({
        mutationFn: mcpApi.disconnect,
        onSuccess: () => {
            addToast("success", "Disconnected from MCP server");
            queryClient.invalidateQueries({ queryKey: ["mcp-status"] });
            queryClient.invalidateQueries({ queryKey: ["mcp-tools"] });
        },
        onError: () => {
            addToast("error", "Failed to disconnect");
        },
    });

    const executeMutation = useMutation({
        mutationFn: mcpApi.executeTool,
        onSuccess: (data) => {
            setExecutionResult(data);
            if (data.success) {
                addToast("success", "Tool executed successfully!");
            } else {
                addToast("error", data.error || "Tool execution failed");
            }
        },
        onError: (error: any) => {
            addToast("error", error.message || "Execution failed");
        },
    });

    const handleConnect = async (e: React.FormEvent) => {
        e.preventDefault();
        connectMutation.mutate({
            server_url: connectForm.server_url,
            tenant_id: connectForm.tenant_id || null,
        });
    };

    const handleExecute = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!selectedTool) return;

        try {
            const args = JSON.parse(executionArgs);
            executeMutation.mutate({
                tool_name: selectedTool.name,
                arguments: args,
            });
        } catch (error) {
            addToast("error", "Invalid JSON arguments");
        }
    };

    const openExecuteModal = (tool: MCPTool) => {
        setSelectedTool(tool);
        setExecutionArgs(JSON.stringify({}, null, 2));
        setExecutionResult(null);
        setShowExecute(true);
    };

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-text-primary">MCP Integration</h1>
                    <p className="text-sm text-text-secondary">
                        Connect to Model Context Protocol servers and execute tools
                    </p>
                </div>
                <div className="flex items-center gap-3">
                    {statusLoading ? (
                        <Skeleton className="h-6 w-24" />
                    ) : (
                        <Badge variant={status?.connected ? "success" : "default"} dot>
                            {status?.connected ? "Connected" : "Disconnected"}
                        </Badge>
                    )}
                    {status?.connected ? (
                        <Button
                            variant="danger"
                            icon={<Unplug className="h-4 w-4" />}
                            onClick={() => disconnectMutation.mutate()}
                            loading={disconnectMutation.isPending}
                        >
                            Disconnect
                        </Button>
                    ) : (
                        <Button
                            icon={<Plug className="h-4 w-4" />}
                            onClick={() => setShowConnect(true)}
                        >
                            Connect Server
                        </Button>
                    )}
                </div>
            </div>

            {!status?.connected ? (
                <EmptyState
                    icon={<Plug className="h-8 w-8" />}
                    title="No MCP Server Connected"
                    description="Connect to an MCP server to access and execute tools."
                    action={
                        <Button
                            icon={<Plug className="h-4 w-4" />}
                            onClick={() => setShowConnect(true)}
                        >
                            Connect to MCP Server
                        </Button>
                    }
                />
            ) : toolsLoading ? (
                <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                    {Array.from({ length: 3 }).map((_, i) => (
                        <Card key={i} className="space-y-3">
                            <Skeleton className="h-6 w-40" />
                            <Skeleton className="h-4 w-full" />
                            <Skeleton className="h-4 w-24" />
                        </Card>
                    ))}
                </div>
            ) : !toolsData?.tools.length ? (
                <EmptyState
                    icon={<Wrench className="h-8 w-8" />}
                    title="No Tools Available"
                    description="The connected MCP server doesn't have any tools available."
                />
            ) : (
                <div className="space-y-4">
                    <div className="flex items-center justify-between">
                        <h2 className="text-lg font-semibold text-text-primary">
                            Available Tools ({toolsData.count})
                        </h2>
                    </div>
                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                        {toolsData.tools.map((tool) => (
                            <Card key={tool.name} hover>
                                <div className="flex items-start gap-3">
                                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl gold-gradient">
                                        <Wrench className="h-5 w-5 text-white" />
                                    </div>
                                    <div className="min-w-0 flex-1">
                                        <h3 className="truncate text-sm font-semibold text-text-primary">
                                            {tool.name}
                                        </h3>
                                        <p className="mt-1 text-xs text-text-muted line-clamp-2">
                                            {tool.description || "No description"}
                                        </p>
                                    </div>
                                </div>

                                <div className="mt-4 flex items-center justify-between border-t border-surface-border pt-3">
                                    <span className="text-xs text-text-muted">
                                        {Object.keys(tool.input_schema.properties || {}).length} parameters
                                    </span>
                                    <Button
                                        size="sm"
                                        icon={<Play className="h-3 w-3" />}
                                        onClick={() => openExecuteModal(tool)}
                                    >
                                        Execute
                                    </Button>
                                </div>
                            </Card>
                        ))}
                    </div>
                </div>
            )}

            <Modal
                open={showConnect}
                onClose={() => setShowConnect(false)}
                title="Connect to MCP Server"
            >
                <form onSubmit={handleConnect} className="space-y-4">
                    <Input
                        label="Server URL"
                        placeholder="https://example.com/api/v1/mcp/server"
                        value={connectForm.server_url}
                        onChange={(e) =>
                            setConnectForm({ ...connectForm, server_url: e.target.value })
                        }
                        required
                    />
                    <Input
                        label="Tenant ID (Optional)"
                        placeholder="tenant-id-here"
                        value={connectForm.tenant_id}
                        onChange={(e) =>
                            setConnectForm({ ...connectForm, tenant_id: e.target.value })
                        }
                    />
                    <div className="flex justify-end gap-3 pt-2">
                        <Button
                            variant="ghost"
                            type="button"
                            onClick={() => setShowConnect(false)}
                        >
                            Cancel
                        </Button>
                        <Button
                            type="submit"
                            loading={connectMutation.isPending}
                            icon={<Plug className="h-4 w-4" />}
                        >
                            Connect
                        </Button>
                    </div>
                </form>
            </Modal>

            <Modal
                open={showExecute}
                onClose={() => setShowExecute(false)}
                title={`Execute: ${selectedTool?.name}`}
            >
                <div className="space-y-4">
                    {selectedTool && (
                        <div className="rounded-lg bg-surface-overlay p-3">
                            <p className="text-xs text-text-muted">
                                {selectedTool.description}
                            </p>
                        </div>
                    )}

                    <form onSubmit={handleExecute} className="space-y-4">
                        <div>
                            <label className="mb-2 block text-sm font-medium text-text-primary">
                                Arguments (JSON)
                            </label>
                            <Textarea
                                value={executionArgs}
                                onChange={(e) => setExecutionArgs(e.target.value)}
                                className="min-h-[120px] font-mono text-xs"
                                placeholder='{"key": "value"}'
                            />
                        </div>

                        {executionResult && (
                            <div className="rounded-lg border border-surface-border bg-surface-raised p-4">
                                <div className="mb-2 flex items-center gap-2">
                                    {executionResult.success ? (
                                        <CheckCircle className="h-4 w-4 text-success" />
                                    ) : (
                                        <XCircle className="h-4 w-4 text-danger" />
                                    )}
                                    <span className="text-sm font-medium text-text-primary">
                                        {executionResult.success ? "Success" : "Failed"}
                                    </span>
                                </div>
                                <pre className="overflow-auto rounded bg-surface-overlay p-3 text-xs text-text-secondary">
                                    {JSON.stringify(
                                        executionResult.success
                                            ? executionResult.result
                                            : executionResult.error,
                                        null,
                                        2
                                    )}
                                </pre>
                            </div>
                        )}

                        <div className="flex justify-end gap-3 pt-2">
                            <Button
                                variant="ghost"
                                type="button"
                                onClick={() => setShowExecute(false)}
                            >
                                Close
                            </Button>
                            <Button
                                type="submit"
                                loading={executeMutation.isPending}
                                icon={<Play className="h-4 w-4" />}
                            >
                                Execute Tool
                            </Button>
                        </div>
                    </form>
                </div>
            </Modal>
        </div>
    );
}
