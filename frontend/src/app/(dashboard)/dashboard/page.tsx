"use client";

import {
    Bot,
    MessageSquare,
    FileText,
    Activity,
    TrendingUp,
    Zap,
    Plus,
} from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuthStore } from "@/lib/stores/auth-store";
import { useDashboardStats, useRecentActivity } from "@/lib/hooks/use-stats";
import { timeAgo } from "@/lib/utils";
import Link from "next/link";

export default function DashboardPage() {
    const { user } = useAuthStore();
    const { data: stats, isLoading: statsLoading } = useDashboardStats();
    const { data: activityData, isLoading: activityLoading } = useRecentActivity();

    const loading = statsLoading || activityLoading;
    const activities = activityData?.activities || [];

    const statCards = stats
        ? [
            {
                label: "Total Agents",
                value: stats.total_agents,
                active: stats.active_agents,
                icon: Bot,
                color: "text-accent-text" as const,
                bg: "bg-accent-muted" as const,
            },
            {
                label: "Chat Sessions",
                value: stats.total_sessions,
                active: stats.active_sessions,
                icon: MessageSquare,
                color: "text-success" as const,
                bg: "bg-success-muted" as const,
            },
            {
                label: "Messages",
                value: stats.total_messages,
                active: null,
                icon: Activity,
                color: "text-amber-400" as const,
                bg: "bg-amber-500/10" as const,
            },
            {
                label: "Documents",
                value: stats.total_documents,
                active: null,
                icon: FileText,
                color: "text-emerald-400" as const,
                bg: "bg-emerald-500/10" as const,
            },
        ]
        : [];

    return (
        <div className="space-y-6">
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-text-primary">Dashboard</h1>
                    <p className="text-sm text-text-secondary">
                        Welcome back, {user?.full_name ?? "User"}
                    </p>
                </div>
                <div className="flex items-center gap-3">
                    <Link href="/agents">
                        <Button size="sm" icon={<Plus className="h-4 w-4" />}>
                            New Agent
                        </Button>
                    </Link>
                </div>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {loading
                    ? Array.from({ length: 4 }).map((_, i) => (
                        <Card key={i} className="space-y-3">
                            <Skeleton className="h-5 w-24" />
                            <Skeleton className="h-8 w-16" />
                            <Skeleton className="h-4 w-20" />
                        </Card>
                    ))
                    : statCards.map((card) => (
                        <Card key={card.label} className="group relative overflow-hidden">
                            <div className="flex items-start justify-between">
                                <div>
                                    <p className="text-xs font-medium uppercase tracking-wider text-text-muted">
                                        {card.label}
                                    </p>
                                    <p className="mt-2 text-3xl font-bold text-text-primary">
                                        {card.value}
                                    </p>
                                    {card.active !== null && (
                                        <div className="mt-2 flex items-center gap-1.5">
                                            <TrendingUp className="h-3.5 w-3.5 text-success" />
                                            <span className="text-xs text-text-secondary">
                                                {card.active} active
                                            </span>
                                        </div>
                                    )}
                                </div>
                                <div className={`rounded-xl ${card.bg} p-2.5`}>
                                    <card.icon className={`h-5 w-5 ${card.color}`} />
                                </div>
                            </div>
                        </Card>
                    ))}
            </div>

            <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                <Card className="lg:col-span-1">
                    <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold text-text-primary">
                        <Zap className="h-4 w-4 text-accent-text" />
                        Quick Actions
                    </h2>
                    <div className="space-y-2">
                        <Link href="/agents" className="block">
                            <button className="flex w-full items-center gap-3 rounded-xl border border-surface-border bg-surface-overlay p-3 text-left transition-all hover:border-accent/30 hover:bg-surface-hover">
                                <Bot className="h-5 w-5 text-accent-text" />
                                <div>
                                    <p className="text-sm font-medium text-text-primary">
                                        Create Agent
                                    </p>
                                    <p className="text-xs text-text-muted">
                                        Set up a new AI assistant
                                    </p>
                                </div>
                            </button>
                        </Link>
                        <Link href="/chat" className="block">
                            <button className="flex w-full items-center gap-3 rounded-xl border border-surface-border bg-surface-overlay p-3 text-left transition-all hover:border-accent/30 hover:bg-surface-hover">
                                <MessageSquare className="h-5 w-5 text-success" />
                                <div>
                                    <p className="text-sm font-medium text-text-primary">
                                        Start Chat
                                    </p>
                                    <p className="text-xs text-text-muted">
                                        Open a conversation
                                    </p>
                                </div>
                            </button>
                        </Link>
                        <Link href="/documents" className="block">
                            <button className="flex w-full items-center gap-3 rounded-xl border border-surface-border bg-surface-overlay p-3 text-left transition-all hover:border-accent/30 hover:bg-surface-hover">
                                <FileText className="h-5 w-5 text-amber-400" />
                                <div>
                                    <p className="text-sm font-medium text-text-primary">
                                        Upload Document
                                    </p>
                                    <p className="text-xs text-text-muted">
                                        Add knowledge to agents
                                    </p>
                                </div>
                            </button>
                        </Link>
                    </div>
                </Card>

                <Card className="lg:col-span-2">
                    <h2 className="mb-4 flex items-center gap-2 text-sm font-semibold text-text-primary">
                        <Activity className="h-4 w-4 text-accent-text" />
                        Recent Activity
                    </h2>
                    {activities.length === 0 ? (
                        <div className="flex flex-col items-center py-8 text-center">
                            <Activity className="mb-2 h-8 w-8 text-text-muted" />
                            <p className="text-sm text-text-secondary">No recent activity</p>
                            <p className="text-xs text-text-muted">
                                Start by creating an agent
                            </p>
                        </div>
                    ) : (
                        <div className="space-y-3">
                            {activities.map((activity, i) => (
                                <div
                                    key={i}
                                    className="flex items-center gap-3 rounded-lg border border-surface-border bg-surface-overlay p-3"
                                >
                                    <Badge variant="accent">{activity.activity_type}</Badge>
                                    <p className="flex-1 truncate text-sm text-text-secondary">
                                        {activity.description}
                                    </p>
                                    {activity.created_at && (
                                        <span className="shrink-0 text-xs text-text-muted">
                                            {timeAgo(activity.created_at)}
                                        </span>
                                    )}
                                </div>
                            ))}
                        </div>
                    )}
                </Card>
            </div>
        </div>
    );
}
