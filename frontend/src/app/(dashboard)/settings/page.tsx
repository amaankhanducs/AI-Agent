"use client";

import { Cpu, Shield, Info } from "lucide-react";
import { Card, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Spinner } from "@/components/ui/skeleton";
import { useLLMProviders } from "@/lib/hooks/use-agents"; // Reusing the hook we made in use-agents

export default function SettingsPage() {
    const { data, isLoading } = useLLMProviders();
    const providers = data?.providers || [];

    return (
        <div className="space-y-6">
            <div>
                <h1 className="text-2xl font-bold text-text-primary">Settings</h1>
                <p className="text-sm text-text-secondary">
                    Platform configuration and LLM providers
                </p>
            </div>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
                {/* LLM Providers */}
                <Card>
                    <div className="mb-4 flex items-center gap-2">
                        <Cpu className="h-4 w-4 text-accent-text" />
                        <CardTitle>Available LLM Providers</CardTitle>
                    </div>
                    {isLoading ? (
                        <div className="flex justify-center py-8">
                            <Spinner />
                        </div>
                    ) : (
                        <div className="space-y-3">
                            {providers.map((p) => (
                                <div
                                    key={p.provider}
                                    className="rounded-lg border border-surface-border bg-surface-overlay p-3"
                                >
                                    <div className="mb-2 flex items-center justify-between">
                                        <p className="text-sm font-semibold capitalize text-text-primary">
                                            {p.provider}
                                        </p>
                                        <Badge variant="accent">{p.models.length} models</Badge>
                                    </div>
                                    <div className="flex flex-wrap gap-1.5">
                                        {p.models.map((m) => (
                                            <Badge key={m} variant="default">
                                                {m}
                                            </Badge>
                                        ))}
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </Card>

                {/* Platform Info */}
                <Card>
                    <div className="mb-4 flex items-center gap-2">
                        <Info className="h-4 w-4 text-accent-text" />
                        <CardTitle>Platform Information</CardTitle>
                    </div>
                    <div className="space-y-3">
                        <div className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-overlay p-3">
                            <span className="text-sm text-text-secondary">API Version</span>
                            <Badge variant="accent">v0.1.0</Badge>
                        </div>
                        <div className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-overlay p-3">
                            <span className="text-sm text-text-secondary">Vector DB</span>
                            <Badge variant="default">Milvus</Badge>
                        </div>
                        <div className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-overlay p-3">
                            <span className="text-sm text-text-secondary">Database</span>
                            <Badge variant="default">PostgreSQL</Badge>
                        </div>
                        <div className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-overlay p-3">
                            <span className="text-sm text-text-secondary">Object Storage</span>
                            <Badge variant="default">MinIO / S3</Badge>
                        </div>
                    </div>
                </Card>

                {/* Security */}
                <Card>
                    <div className="mb-4 flex items-center gap-2">
                        <Shield className="h-4 w-4 text-accent-text" />
                        <CardTitle>Security</CardTitle>
                    </div>
                    <div className="space-y-3">
                        <div className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-overlay p-3">
                            <span className="text-sm text-text-secondary">
                                Authentication
                            </span>
                            <Badge variant="success">JWT</Badge>
                        </div>
                        <div className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-overlay p-3">
                            <span className="text-sm text-text-secondary">
                                Password Hashing
                            </span>
                            <Badge variant="success">bcrypt</Badge>
                        </div>
                        <div className="flex items-center justify-between rounded-lg border border-surface-border bg-surface-overlay p-3">
                            <span className="text-sm text-text-secondary">Encryption</span>
                            <Badge variant="success">Fernet (AES-128)</Badge>
                        </div>
                    </div>
                </Card>
            </div>
        </div>
    );
}
