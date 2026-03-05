"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
    ArrowLeft,
    Bot,
    Save,
    Cpu,
    Brain,
    Database,
    Sliders,
} from "lucide-react";
import { Card, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import { PageLoader } from "@/components/ui/skeleton";
import { useUIStore } from "@/lib/stores/ui-store";
import {
    useAgentDetails,
    useUpdateAgentSettings,
    useUpdateAgent,
} from "@/lib/hooks/use-agents";
import type { UpdateAgentSettingsRequest } from "@/lib/types";

export default function AgentDetailPage() {
    const { id } = useParams<{ id: string }>();
    const router = useRouter();
    const { addToast } = useUIStore();

    const { data, isLoading } = useAgentDetails(id);
    const updateSettingsMutation = useUpdateAgentSettings();
    const updateAgentMutation = useUpdateAgent();

    const [settings, setSettings] = useState<UpdateAgentSettingsRequest>({});
    const [agentData, setAgentData] = useState<{ name: string; description: string }>({
        name: "",
        description: "",
    });

    useEffect(() => {
        if (data) {
            setSettings({
                llm_provider: data.settings.llm_provider,
                llm_model: data.settings.llm_model,
                llm_temperature: data.settings.llm_temperature,
                llm_max_tokens: data.settings.llm_max_tokens,
                llm_system_prompt: data.settings.llm_system_prompt,
                preserve_memory: data.settings.preserve_memory,
                allow_websearch: data.settings.allow_websearch,
                vector_chunk_size: data.settings.vector_chunk_size,
                vector_chunk_overlap: data.settings.vector_chunk_overlap,
                vector_max_chunks: data.settings.vector_max_chunks,
                vector_similarity_threshold: data.settings.vector_similarity_threshold,
            });
            setAgentData({
                name: data.agent.name,
                description: data.agent.description,
            });
        }
    }, [data]);

    const handleSave = async () => {
        try {
            await Promise.all([
                updateAgentMutation.mutateAsync({
                    agentId: id,
                    data: agentData,
                }),
                updateSettingsMutation.mutateAsync({
                    agentId: id,
                    fullUpdate: settings,
                }),
            ]);
            addToast("success", "Agent updated successfully!");
        } catch {
            addToast("error", "Failed to update agent");
        }
    };

    if (isLoading) return <PageLoader />;
    if (!data) return null;

    const { agent } = data;

    return (
        <div className="space-y-6">
            <div className="flex items-center gap-4">
                <button
                    onClick={() => router.push("/agents")}
                    className="rounded-lg p-2 text-text-muted transition-colors hover:bg-surface-overlay hover:text-text-primary"
                >
                    <ArrowLeft className="h-5 w-5" />
                </button>
                <div className="flex h-12 w-12 items-center justify-center rounded-xl gold-gradient">
                    <Bot className="h-6 w-6 text-white" />
                </div>
                <div className="flex-1 space-y-2">
                    <div className="flex items-center gap-2">
                        <Input
                            value={agentData.name}
                            onChange={(e) =>
                                setAgentData({ ...agentData, name: e.target.value })
                            }
                            className="font-bold text-lg h-9 w-64"
                            placeholder="Agent Name"
                        />
                        <Badge variant={agent.is_active ? "success" : "danger"} dot>
                            {agent.is_active ? "Active" : "Inactive"}
                        </Badge>
                    </div>
                    <Input
                        value={agentData.description}
                        onChange={(e) =>
                            setAgentData({ ...agentData, description: e.target.value })
                        }
                        className="text-sm h-8 w-full max-w-md"
                        placeholder="Description"
                    />
                </div>
                <Button
                    icon={<Save className="h-4 w-4" />}
                    loading={updateAgentMutation.isPending || updateSettingsMutation.isPending}
                    onClick={handleSave}
                >
                    Save Settings
                </Button>
            </div>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                <Card>
                    <div className="mb-4 flex items-center gap-2">
                        <Cpu className="h-4 w-4 text-accent-text" />
                        <CardTitle>LLM Configuration</CardTitle>
                    </div>
                    <div className="space-y-4">
                        <Input
                            label="Provider"
                            value={settings.llm_provider ?? ""}
                            onChange={(e) =>
                                setSettings({ ...settings, llm_provider: e.target.value })
                            }
                        />
                        <Input
                            label="Model"
                            value={settings.llm_model ?? ""}
                            onChange={(e) =>
                                setSettings({ ...settings, llm_model: e.target.value })
                            }
                        />
                        <div className="grid grid-cols-2 gap-4">
                            <Input
                                label="Temperature"
                                type="number"
                                step="0.1"
                                min="0"
                                max="2"
                                value={settings.llm_temperature ?? 0.7}
                                onChange={(e) =>
                                    setSettings({
                                        ...settings,
                                        llm_temperature: parseFloat(e.target.value),
                                    })
                                }
                            />
                            <Input
                                label="Max Tokens"
                                type="number"
                                min="1"
                                max="128000"
                                value={settings.llm_max_tokens ?? 4096}
                                onChange={(e) =>
                                    setSettings({
                                        ...settings,
                                        llm_max_tokens: parseInt(e.target.value, 10),
                                    })
                                }
                            />
                        </div>
                    </div>
                </Card>

                <Card>
                    <div className="mb-4 flex items-center gap-2">
                        <Brain className="h-4 w-4 text-accent-text" />
                        <CardTitle>System Prompt</CardTitle>
                    </div>
                    <Textarea
                        value={settings.llm_system_prompt ?? ""}
                        onChange={(e) =>
                            setSettings({ ...settings, llm_system_prompt: e.target.value })
                        }
                        className="min-h-[200px] font-mono text-xs"
                        placeholder="You are a helpful AI assistant..."
                    />
                </Card>

                <Card>
                    <div className="mb-4 flex items-center gap-2">
                        <Database className="h-4 w-4 text-accent-text" />
                        <CardTitle>RAG Configuration</CardTitle>
                    </div>
                    <div className="space-y-4">
                        <div className="grid grid-cols-2 gap-4">
                            <Input
                                label="Chunk Size"
                                type="number"
                                min="100"
                                max="4000"
                                value={settings.vector_chunk_size ?? 500}
                                onChange={(e) =>
                                    setSettings({
                                        ...settings,
                                        vector_chunk_size: parseInt(e.target.value, 10),
                                    })
                                }
                            />
                            <Input
                                label="Chunk Overlap"
                                type="number"
                                min="0"
                                max="500"
                                value={settings.vector_chunk_overlap ?? 50}
                                onChange={(e) =>
                                    setSettings({
                                        ...settings,
                                        vector_chunk_overlap: parseInt(e.target.value, 10),
                                    })
                                }
                            />
                        </div>
                        <div className="grid grid-cols-2 gap-4">
                            <Input
                                label="Max Chunks"
                                type="number"
                                min="1"
                                max="20"
                                value={settings.vector_max_chunks ?? 5}
                                onChange={(e) =>
                                    setSettings({
                                        ...settings,
                                        vector_max_chunks: parseInt(e.target.value, 10),
                                    })
                                }
                            />
                            <Input
                                label="Similarity Threshold"
                                type="number"
                                step="0.05"
                                min="0"
                                max="1"
                                value={settings.vector_similarity_threshold ?? 0.7}
                                onChange={(e) =>
                                    setSettings({
                                        ...settings,
                                        vector_similarity_threshold: parseFloat(e.target.value),
                                    })
                                }
                            />
                        </div>
                    </div>
                </Card>

                <Card>
                    <div className="mb-4 flex items-center gap-2">
                        <Sliders className="h-4 w-4 text-accent-text" />
                        <CardTitle>Behavior</CardTitle>
                    </div>
                    <div className="space-y-4">
                        <label className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-overlay p-3 cursor-pointer">
                            <div>
                                <p className="text-sm font-medium text-text-primary">
                                    Preserve Memory
                                </p>
                                <p className="text-xs text-text-muted">
                                    Keep conversation context across sessions
                                </p>
                            </div>
                            <input
                                type="checkbox"
                                checked={settings.preserve_memory ?? false}
                                onChange={(e) =>
                                    setSettings({
                                        ...settings,
                                        preserve_memory: e.target.checked,
                                    })
                                }
                                className="h-4 w-4 rounded border-surface-border bg-surface-raised text-accent accent-amber-600 focus:ring-accent"
                            />
                        </label>
                        <label className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-overlay p-3 cursor-pointer">
                            <div>
                                <p className="text-sm font-medium text-text-primary">
                                    Allow Web Search
                                </p>
                                <p className="text-xs text-text-muted">
                                    Enable the agent to search the web
                                </p>
                            </div>
                            <input
                                type="checkbox"
                                checked={settings.allow_websearch ?? false}
                                onChange={(e) =>
                                    setSettings({
                                        ...settings,
                                        allow_websearch: e.target.checked,
                                    })
                                }
                                className="h-4 w-4 rounded border-surface-border bg-surface-raised text-accent accent-amber-600 focus:ring-accent"
                            />
                        </label>
                    </div>
                </Card>
            </div>
        </div>
    );
}
