"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Bot, Plus, Settings, Trash2, Hexagon } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input, Textarea } from "@/components/ui/input";
import { Modal } from "@/components/ui/modal";
import { Skeleton, EmptyState } from "@/components/ui/skeleton";
import { useUIStore } from "@/lib/stores/ui-store";
import {
    useAgents,
    useCreateAgent,
    useDeleteAgent,
} from "@/lib/hooks/use-agents";
import { formatDate } from "@/lib/utils";

export default function AgentsPage() {
    const { addToast } = useUIStore();
    const router = useRouter();

    const { data: agents = [], isLoading } = useAgents();
    const createMutation = useCreateAgent();
    const deleteMutation = useDeleteAgent();

    const [showCreate, setShowCreate] = useState(false);
    const [form, setForm] = useState({
        name: "",
        description: "",
        system_prompt: "You are a helpful AI assistant.",
        create_data_store: true,
    });

    const handleCreate = async (e: React.FormEvent) => {
        e.preventDefault();

        createMutation.mutate(
            {
                name: form.name,
                description: form.description,
                system_prompt: form.system_prompt,
                create_data_store: form.create_data_store,
            },
            {
                onSuccess: () => {
                    addToast("success", "Agent created successfully!");
                    setShowCreate(false);
                    setForm({
                        name: "",
                        description: "",
                        system_prompt: "You are a helpful AI assistant.",
                        create_data_store: true,
                    });
                },
                onError: () => {
                    addToast("error", "Failed to create agent");
                },
            }
        );
    };

    const handleDelete = async (agentId: string) => {
        if (confirm("Are you sure you want to delete this agent?")) {
            deleteMutation.mutate(agentId, {
                onSuccess: () => addToast("success", "Agent deleted"),
                onError: () => addToast("error", "Failed to delete agent"),
            });
        }
    };

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-text-primary">Agents</h1>
                    <p className="text-sm text-text-secondary">
                        Manage your AI agents and their configurations
                    </p>
                </div>
                <Button
                    icon={<Plus className="h-4 w-4" />}
                    onClick={() => setShowCreate(true)}
                >
                    Create Agent
                </Button>
            </div>

            {isLoading ? (
                <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                    {Array.from({ length: 3 }).map((_, i) => (
                        <Card key={i} className="space-y-3">
                            <Skeleton className="h-6 w-40" />
                            <Skeleton className="h-4 w-full" />
                            <Skeleton className="h-4 w-24" />
                        </Card>
                    ))}
                </div>
            ) : agents.length === 0 ? (
                <EmptyState
                    icon={<Bot className="h-8 w-8" />}
                    title="No Agents Yet"
                    description="Create your first AI agent to get started with intelligent conversations."
                    action={
                        <Button
                            icon={<Plus className="h-4 w-4" />}
                            onClick={() => setShowCreate(true)}
                        >
                            Create Your First Agent
                        </Button>
                    }
                />
            ) : (
                <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                    {agents.map((agent) => (
                        <Card key={agent.id} hover>
                            <div className="flex items-start justify-between">
                                <div className="flex items-center gap-3">
                                    <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl gold-gradient">
                                        <Bot className="h-5 w-5 text-white" />
                                    </div>
                                    <div className="min-w-0">
                                        <h3 className="truncate text-sm font-semibold text-text-primary">
                                            {agent.name}
                                        </h3>
                                        <p className="truncate text-xs text-text-muted">
                                            {agent.description || "No description"}
                                        </p>
                                    </div>
                                </div>
                                <Badge variant={agent.is_active ? "success" : "danger"} dot>
                                    {agent.is_active ? "Active" : "Inactive"}
                                </Badge>
                            </div>

                            <div className="mt-4 flex items-center justify-between border-t border-surface-border pt-3">
                                <span className="text-xs text-text-muted">
                                    Created {formatDate(agent.created_at)}
                                </span>
                                <div className="flex items-center gap-1">
                                    <button
                                        onClick={() => router.push(`/agents/${agent.id}`)}
                                        className="rounded-lg p-1.5 text-text-muted transition-colors hover:bg-surface-overlay hover:text-accent-text"
                                        aria-label="Settings"
                                    >
                                        <Settings className="h-4 w-4" />
                                    </button>
                                    <button
                                        onClick={() => handleDelete(agent.id)}
                                        className="rounded-lg p-1.5 text-text-muted transition-colors hover:bg-danger-muted hover:text-danger"
                                        aria-label="Delete"
                                    >
                                        <Trash2 className="h-4 w-4" />
                                    </button>
                                </div>
                            </div>
                        </Card>
                    ))}
                </div>
            )}

            <Modal
                open={showCreate}
                onClose={() => setShowCreate(false)}
                title="Create New Agent"
            >
                <form onSubmit={handleCreate} className="space-y-4">
                    <Input
                        label="Agent Name"
                        placeholder="My AI Assistant"
                        value={form.name}
                        onChange={(e) => setForm({ ...form, name: e.target.value })}
                        required
                    />
                    <Textarea
                        label="Description"
                        placeholder="What does this agent do?"
                        value={form.description}
                        onChange={(e) => setForm({ ...form, description: e.target.value })}
                    />
                    <Textarea
                        label="System Prompt"
                        placeholder="You are a helpful AI assistant."
                        value={form.system_prompt}
                        onChange={(e) =>
                            setForm({ ...form, system_prompt: e.target.value })
                        }
                        className="min-h-[100px] font-mono text-xs"
                    />
                    <label className="flex items-center justify-between rounded-xl border border-surface-border bg-surface-overlay p-3">
                        <div className="pr-4">
                            <p className="text-sm font-medium text-text-primary">
                                Enable Knowledge Base (RAG)
                            </p>
                            <p className="text-xs text-text-muted">
                                Creates a vector store so your uploaded documents can be retrieved during chat.
                            </p>
                        </div>
                        <input
                            type="checkbox"
                            checked={form.create_data_store}
                            onChange={(e) =>
                                setForm({ ...form, create_data_store: e.target.checked })
                            }
                            className="h-4 w-4 rounded border-surface-border bg-surface-raised text-accent accent-amber-600 focus:ring-accent"
                        />
                    </label>
                    <div className="flex justify-end gap-3 pt-2">
                        <Button
                            variant="ghost"
                            type="button"
                            onClick={() => setShowCreate(false)}
                        >
                            Cancel
                        </Button>
                        <Button
                            type="submit"
                            loading={createMutation.isPending}
                            icon={<Hexagon className="h-4 w-4" />}
                        >
                            Create Agent
                        </Button>
                    </div>
                </form>
            </Modal>
        </div>
    );
}
