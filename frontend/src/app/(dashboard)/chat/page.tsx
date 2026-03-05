"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import {
    Send,
    Bot,
    User,
    Plus,
    MessageSquare,
    ThumbsUp,
    ThumbsDown,
    Loader2,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { EmptyState, Spinner } from "@/components/ui/skeleton";
import { useUIStore } from "@/lib/stores/ui-store";
import { useAgents } from "@/lib/hooks/use-agents";
import {
    useSessions,
    useSessionDetails,
    useCreateSession,
} from "@/lib/hooks/use-sessions";
import {
    useSendMessage,
    useSubmitFeedback,
} from "@/lib/hooks/use-messages";
import { timeAgo, cn } from "@/lib/utils";
import type { RagSource, Session } from "@/lib/types";

export default function ChatPage() {
    const { addToast } = useUIStore();
    const messagesEndRef = useRef<HTMLDivElement>(null);
    const inputRef = useRef<HTMLTextAreaElement>(null);

    const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
    const [selectedAgentId, setSelectedAgentId] = useState<string>("");
    const [input, setInput] = useState("");
    const [openSources, setOpenSources] = useState<Record<number, boolean>>({});
    const [ragByMessageId, setRagByMessageId] = useState<Record<number, RagSource[]>>({});

    const { data: agents = [] } = useAgents();
    useEffect(() => {
        if (!selectedAgentId && agents.length > 0) {
            setSelectedAgentId(agents[0].id);
        }
    }, [agents, selectedAgentId]);

    const { data: sessionsData, isLoading: loadingSessions } = useSessions(
        selectedAgentId || undefined,
    );
    const sessions = useMemo(
        () => sessionsData?.sessions ?? [],
        [sessionsData?.sessions],
    );

    const { data: sessionDetails, isLoading: loadingMessages } = useSessionDetails(
        activeSessionId || ""
    );

    const createSessionMutation = useCreateSession();
    const sendMessageMutation = useSendMessage();
    const feedbackMutation = useSubmitFeedback();

    useEffect(() => {
        if (activeSessionId && sessions.length > 0) {
            const stillVisible = sessions.some((s) => s.session_id === activeSessionId);
            if (!stillVisible) setActiveSessionId(null);
        }
    }, [activeSessionId, sessions]);

    const activeSession = sessions.find(s => s.session_id === activeSessionId) ||
        (sessionDetails ? { ...sessionDetails.session, session_id: activeSessionId! } as Session : null);

    const messages = useMemo(
        () => sessionDetails?.messages ?? [],
        [sessionDetails?.messages],
    );

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages, sendMessageMutation.isPending]);

    const handleCreateSession = () => {
        if (agents.length === 0) {
            addToast("error", "Create an agent first");
            return;
        }
        if (!selectedAgentId) {
            addToast("error", "Select an agent first");
            return;
        }
        createSessionMutation.mutate(
            {
                agent_id: selectedAgentId,
                title: `Chat ${new Date().toLocaleString()}`,
            },
            {
                onSuccess: (newSession) => {
                    setActiveSessionId(newSession.session_id);
                },
                onError: () => addToast("error", "Failed to create session"),
            }
        );
    };

    const handleSendMessage = () => {
        if (!input.trim() || !activeSessionId || sendMessageMutation.isPending) return;
        const userMsg = input.trim();
        setInput("");
        inputRef.current?.focus();

        sendMessageMutation.mutate(
            {
                session_id: activeSessionId,
                conversation_id: activeSessionId,
                message: userMsg,
            },
            {
                onSuccess: (data) => {
                    if (data?.id && Array.isArray((data as any).rag_sources)) {
                        setRagByMessageId((prev) => ({
                            ...prev,
                            [data.id]: (data as any).rag_sources as RagSource[],
                        }));
                    }
                },
                onError: () => {
                    addToast("error", "Failed to send message");
                    setInput(userMsg);
                },
            }
        );
    };

    const handleFeedback = (messageId: number, isPositive: boolean) => {
        feedbackMutation.mutate(
            {
                message_id: messageId,
                is_positive: isPositive,
            },
            {
                onSuccess: () => addToast("success", "Feedback submitted"),
                onError: () => addToast("error", "Failed to submit feedback"),
            }
        );
    };

    const handleKeyDown = (e: React.KeyboardEvent) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    };

    return (
        <div className="flex h-[calc(100vh-48px)] gap-4">
            <div className="flex w-72 shrink-0 flex-col rounded-xl border border-surface-border bg-surface-raised">
                <div className="flex items-center justify-between border-b border-surface-border p-4">
                    <div className="min-w-0">
                        <h2 className="text-sm font-semibold text-text-primary">Chat</h2>
                        <p className="text-xs text-text-muted truncate">
                            {agents.length === 0 ? "No agents" : "Select an agent"}
                        </p>
                    </div>
                    <Button
                        size="sm"
                        variant="ghost"
                        icon={<Plus className="h-4 w-4" />}
                        onClick={handleCreateSession}
                        loading={createSessionMutation.isPending}
                        disabled={!selectedAgentId || agents.length === 0}
                    >
                        New
                    </Button>
                </div>
                <div className="border-b border-surface-border p-3">
                    <select
                        value={selectedAgentId}
                        onChange={(e) => {
                            setSelectedAgentId(e.target.value);
                            setActiveSessionId(null);
                        }}
                        disabled={agents.length === 0}
                        className="w-full rounded-lg border border-surface-border bg-surface-overlay px-3 py-2 text-sm text-text-primary focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-50"
                    >
                        {agents.length === 0 ? (
                            <option value="">No agents available</option>
                        ) : (
                            agents.map((a) => (
                                <option key={a.id} value={a.id}>
                                    {a.name}
                                </option>
                            ))
                        )}
                    </select>
                </div>
                <div className="flex-1 overflow-y-auto p-2">
                    {loadingSessions ? (
                        <div className="flex justify-center py-8">
                            <Spinner />
                        </div>
                    ) : sessions.length === 0 ? (
                        <div className="py-8 text-center text-xs text-text-muted">
                            No sessions yet
                        </div>
                    ) : (
                        <div className="space-y-1">
                            {sessions.map((session) => (
                                <button
                                    key={session.id}
                                    onClick={() => setActiveSessionId(session.session_id)}
                                    className={cn(
                                        "flex w-full flex-col items-start rounded-lg px-3 py-2.5 text-left transition-all",
                                        activeSessionId === session.session_id
                                            ? "bg-accent-muted text-accent-text"
                                            : "text-text-secondary hover:bg-surface-overlay hover:text-text-primary",
                                    )}
                                >
                                    <span className="truncate text-sm font-medium w-full">
                                        {session.title || "Untitled"}
                                    </span>
                                    <span className="text-xs opacity-60">
                                        {timeAgo(session.created_at)}
                                    </span>
                                </button>
                            ))}
                        </div>
                    )}
                </div>
            </div>

            <div className="flex flex-1 flex-col rounded-xl border border-surface-border bg-surface-raised">
                {!activeSessionId ? (
                    <div className="flex flex-1 items-center justify-center">
                        <EmptyState
                            icon={<MessageSquare className="h-8 w-8" />}
                            title="Select or Create a Session"
                            description="Choose an existing session from the sidebar or create a new one to start chatting."
                            action={
                                <Button
                                    icon={<Plus className="h-4 w-4" />}
                                    onClick={handleCreateSession}
                                >
                                    New Chat Session
                                </Button>
                            }
                        />
                    </div>
                ) : (
                    <>
                        <div className="flex items-center gap-3 border-b border-surface-border px-4 py-3">
                            <div className="flex h-8 w-8 items-center justify-center rounded-lg gold-gradient">
                                <Bot className="h-4 w-4 text-white" />
                            </div>
                            <div className="flex-1 min-w-0">
                                <h3 className="truncate text-sm font-semibold text-text-primary">
                                    {activeSession?.title || "Chat Session"}
                                </h3>
                                <p className="text-xs text-text-muted">
                                    Session {activeSessionId.slice(0, 8)}
                                </p>
                            </div>
                            <Badge variant="success" dot>
                                {activeSession?.status || "active"}
                            </Badge>
                        </div>

                        <div className="flex-1 overflow-y-auto px-4 py-4">
                            {loadingMessages && messages.length === 0 ? (
                                <div className="flex justify-center py-8">
                                    <Spinner />
                                </div>
                            ) : messages.length === 0 ? (
                                <div className="flex flex-col items-center py-16 text-center">
                                    <Bot className="mb-3 h-10 w-10 text-text-muted" />
                                    <p className="text-sm text-text-secondary">
                                        Send a message to start the conversation
                                    </p>
                                </div>
                            ) : (
                                <div className="space-y-4">
                                    {messages.map((msg) => (
                                        <div
                                            key={msg.id}
                                            className={cn(
                                                "flex gap-3",
                                                msg.role === "user" ? "justify-end" : "justify-start",
                                            )}
                                        >
                                            {msg.role !== "user" && (
                                                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg gold-gradient">
                                                    <Bot className="h-4 w-4 text-white" />
                                                </div>
                                            )}
                                            <div
                                                className={cn(
                                                    "max-w-[70%] rounded-2xl px-4 py-3",
                                                    msg.role === "user"
                                                        ? "gold-gradient text-white"
                                                        : "border border-surface-border bg-surface-overlay text-text-primary",
                                                )}
                                            >
                                                <p className="whitespace-pre-wrap text-sm leading-relaxed">
                                                    {msg.content}
                                                </p>
                                                <div className="mt-2 flex items-center gap-2">
                                                    <span className="text-[10px] opacity-50">
                                                        {msg.created_at
                                                            ? new Date(msg.created_at).toLocaleTimeString(
                                                                "en-US",
                                                                { hour: "2-digit", minute: "2-digit" },
                                                            )
                                                            : ""}
                                                    </span>
                                                    {msg.role === "assistant" && (
                                                        <div className="flex items-center gap-0.5">
                                                            <button
                                                                onClick={() =>
                                                                    setOpenSources((s) => ({
                                                                        ...s,
                                                                        [msg.id]: !s[msg.id],
                                                                    }))
                                                                }
                                                                className="rounded-md px-2 py-1 text-[11px] font-medium text-text-muted hover:text-accent-text transition-colors"
                                                                aria-label="Toggle sources"
                                                            >
                                                                Sources
                                                            </button>
                                                            <button
                                                                onClick={() => handleFeedback(msg.id, true)}
                                                                className="rounded-md p-1 text-text-muted transition-colors hover:text-success"
                                                                aria-label="Thumbs up"
                                                            >
                                                                <ThumbsUp className="h-3 w-3" />
                                                            </button>
                                                            <button
                                                                onClick={() => handleFeedback(msg.id, false)}
                                                                className="rounded-md p-1 text-text-muted transition-colors hover:text-danger"
                                                                aria-label="Thumbs down"
                                                            >
                                                                <ThumbsDown className="h-3 w-3" />
                                                            </button>
                                                        </div>
                                                    )}
                                                </div>
                                                {msg.role === "assistant" && openSources[msg.id] && (
                                                    <div className="mt-3 space-y-2 rounded-xl border border-surface-border bg-surface-raised p-3">
                                                        {((ragByMessageId[msg.id] ?? (msg as any).rag_sources) as RagSource[] | undefined)?.length ? (
                                                            <>
                                                                <p className="text-xs font-semibold text-text-secondary">
                                                                    Retrieved sources (RAG)
                                                                </p>
                                                                {(ragByMessageId[msg.id] ?? ((msg as any).rag_sources as RagSource[])).map((s, idx) => (
                                                                    <div key={idx} className="rounded-lg border border-surface-border bg-surface-overlay p-2">
                                                                        <div className="flex items-center justify-between gap-2">
                                                                            <p className="truncate text-xs font-medium text-text-primary">
                                                                                {s.source ?? "unknown"}
                                                                            </p>
                                                                            {typeof s.score === "number" && (
                                                                                <span className="shrink-0 text-[10px] text-text-muted">
                                                                                    score {s.score.toFixed(2)}
                                                                                </span>
                                                                            )}
                                                                        </div>
                                                                        {s.snippet && (
                                                                            <p className="mt-1 text-xs text-text-secondary">
                                                                                {s.snippet}
                                                                            </p>
                                                                        )}
                                                                    </div>
                                                                ))}
                                                            </>
                                                        ) : (
                                                            <p className="text-xs text-text-muted">
                                                                No retrieved sources (model-only answer)
                                                            </p>
                                                        )}
                                                    </div>
                                                )}
                                            </div>
                                            {msg.role === "user" && (
                                                <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-surface-overlay">
                                                    <User className="h-4 w-4 text-text-secondary" />
                                                </div>
                                            )}
                                        </div>
                                    ))}
                                    {sendMessageMutation.isPending && (
                                        <div className="flex gap-3">
                                            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg gold-gradient">
                                                <Bot className="h-4 w-4 text-white" />
                                            </div>
                                            <div className="flex items-center gap-2 rounded-2xl border border-surface-border bg-surface-overlay px-4 py-3">
                                                <Loader2 className="h-4 w-4 animate-spin text-accent-text" />
                                                <span className="text-sm text-text-muted">
                                                    Thinking...
                                                </span>
                                            </div>
                                        </div>
                                    )}
                                    <div ref={messagesEndRef} />
                                </div>
                            )}
                        </div>

                        <div className="border-t border-surface-border p-4">
                            <div className="flex items-end gap-3">
                                <div className="relative flex-1">
                                    <textarea
                                        ref={inputRef}
                                        value={input}
                                        onChange={(e) => setInput(e.target.value)}
                                        onKeyDown={handleKeyDown}
                                        placeholder="Type your message..."
                                        rows={1}
                                        className="w-full resize-none rounded-xl border border-surface-border bg-surface-overlay px-4 py-3 text-sm text-text-primary placeholder:text-text-muted focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20"
                                        style={{ maxHeight: "120px" }}
                                        onInput={(e) => {
                                            const target = e.target as HTMLTextAreaElement;
                                            target.style.height = "auto";
                                            target.style.height = `${Math.min(target.scrollHeight, 120)}px`;
                                        }}
                                    />
                                </div>
                                <Button
                                    onClick={handleSendMessage}
                                    disabled={!input.trim() || sendMessageMutation.isPending}
                                    icon={<Send className="h-4 w-4" />}
                                    className="shrink-0"
                                >
                                    Send
                                </Button>
                            </div>
                        </div>
                    </>
                )}
            </div>
        </div>
    );
}
