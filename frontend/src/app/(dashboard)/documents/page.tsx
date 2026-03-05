"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import {
    FileText,
    Upload,
    Trash2,
    Download,
    Info,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { EmptyState, Skeleton } from "@/components/ui/skeleton";
import { useUIStore } from "@/lib/stores/ui-store";
import { useAgents } from "@/lib/hooks/use-agents";
import {
    useDocuments,
    useUploadDocument,
    useDeleteDocument,
    useDownloadDocument,
} from "@/lib/hooks/use-documents";
import { formatBytes, formatDate, cn } from "@/lib/utils";

export default function DocumentsPage() {
    const { addToast } = useUIStore();
    const fileInputRef = useRef<HTMLInputElement>(null);
    const router = useRouter();

    const [selectedAgentId, setSelectedAgentId] = useState<string>("");
    const [dragActive, setDragActive] = useState(false);

    // Queries
    const { data: agents = [], isLoading: agentsLoading } = useAgents();

    useEffect(() => {
        if (!selectedAgentId && agents.length > 0) {
            setSelectedAgentId(agents[0].id);
        }
    }, [agents, selectedAgentId]);

    const { data: documentsData, isLoading: docsLoading } = useDocuments(
        selectedAgentId || undefined,
    );

    const documents = documentsData?.documents || [];
    const loading = agentsLoading || (!!selectedAgentId && docsLoading);

    // Mutations
    const uploadMutation = useUploadDocument();
    const deleteMutation = useDeleteDocument();
    const downloadMutation = useDownloadDocument();

    const handleUpload = async (files: FileList | null) => {
        if (!files || !selectedAgentId) return;

        const uploads = Array.from(files).map((file) =>
            uploadMutation.mutateAsync({
                agentId: selectedAgentId,
                file
            })
        );

        try {
            await Promise.all(uploads);
            addToast("success", `${files.length} file(s) uploaded`);
        } catch {
            addToast("error", "Some files failed to upload");
        }
    };

    const handleDelete = (id: number) => {
        if (!confirm("Delete this document?")) return;
        deleteMutation.mutate(id, {
            onSuccess: () => addToast("success", "Document deleted"),
            onError: () => addToast("error", "Failed to delete document"),
        });
    };

    const handleDownload = (id: number) => {
        downloadMutation.mutate(id, {
            onSuccess: ({ url }) => {
                window.open(url, "_blank");
            },
            onError: () => addToast("error", "Failed to generate download link"),
        });
    };

    const handleDrag = (e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.type === "dragenter" || e.type === "dragover") {
            setDragActive(true);
        } else {
            setDragActive(false);
        }
    };

    const handleDrop = (e: React.DragEvent) => {
        e.preventDefault();
        setDragActive(false);
        handleUpload(e.dataTransfer.files);
    };

    const getFileIcon = (mime: string) => {
        if (mime.includes("pdf")) return "📄";
        if (mime.includes("word") || mime.includes("docx")) return "📝";
        if (mime.includes("text")) return "📃";
        return "📎";
    };

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-bold text-text-primary">Documents</h1>
                    <p className="text-sm text-text-secondary">
                        Upload and manage knowledge base documents for your agents
                    </p>
                </div>
                <div className="flex items-center gap-3">
                    {agents.length > 0 && (
                        <select
                            value={selectedAgentId}
                            onChange={(e) => setSelectedAgentId(e.target.value)}
                            className="rounded-lg border border-surface-border bg-surface-raised px-3 py-2 text-sm text-text-primary focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20"
                        >
                            {agents.map((a) => (
                                <option key={a.id} value={a.id}>
                                    {a.name}
                                </option>
                            ))}
                        </select>
                    )}
                    <Button
                        icon={<Upload className="h-4 w-4" />}
                        onClick={() => fileInputRef.current?.click()}
                        loading={uploadMutation.isPending}
                        disabled={!selectedAgentId}
                    >
                        Upload
                    </Button>
                    <input
                        ref={fileInputRef}
                        type="file"
                        accept=".pdf,.txt,.doc,.docx"
                        multiple
                        className="hidden"
                        onChange={(e) => handleUpload(e.target.files)}
                    />
                </div>
            </div>

            {/* Drop Zone */}
            <div
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                className={cn(
                    "flex flex-col items-center justify-center rounded-xl border-2 border-dashed p-8 transition-colors",
                    dragActive
                        ? "border-accent bg-accent-muted"
                        : "border-surface-border bg-surface-raised/50",
                )}
            >
                <Upload
                    className={cn(
                        "mb-3 h-8 w-8",
                        dragActive ? "text-accent" : "text-text-muted",
                    )}
                />
                <p className="text-sm font-medium text-text-secondary">
                    {dragActive
                        ? "Drop files to upload"
                        : "Drag & drop files here, or click Upload"}
                </p>
                <p className="mt-1 text-xs text-text-muted">
                    Supports PDF, TXT, DOC, DOCX up to 16MB
                </p>
            </div>

            {/* Document List */}
            {loading ? (
                <div className="space-y-3">
                    {Array.from({ length: 3 }).map((_, i) => (
                        <div
                            key={i}
                            className="flex items-center gap-4 rounded-xl border border-surface-border bg-surface-raised p-4"
                        >
                            <Skeleton className="h-10 w-10 rounded-lg" />
                            <div className="flex-1 space-y-2">
                                <Skeleton className="h-4 w-48" />
                                <Skeleton className="h-3 w-24" />
                            </div>
                        </div>
                    ))}
                </div>
            ) : documents.length === 0 ? (
                <EmptyState
                    icon={<FileText className="h-8 w-8" />}
                    title="No Documents"
                    description={
                        selectedAgentId
                            ? "Upload documents to build your agent's knowledge base."
                            : "Create an agent first to upload documents."
                    }
                    action={
                        <Button
                            icon={<Upload className="h-4 w-4" />}
                            onClick={() => fileInputRef.current?.click()}
                            disabled={!selectedAgentId}
                        >
                            Upload First Document
                        </Button>
                    }
                />
            ) : (
                <div className="space-y-2">
                    {documents.map((doc) => (
                        <div
                            key={doc.id}
                            className="flex items-center gap-4 rounded-xl border border-surface-border bg-surface-raised p-4 transition-colors hover:bg-surface-hover"
                        >
                            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-surface-overlay text-lg">
                                {getFileIcon(doc.mime_type)}
                            </div>
                            <div className="min-w-0 flex-1">
                                <p className="truncate text-sm font-medium text-text-primary">
                                    {doc.file_name}
                                </p>
                                <div className="flex items-center gap-2 text-xs text-text-muted">
                                    <span>{formatBytes(doc.file_size)}</span>
                                    <span>•</span>
                                    <span>{formatDate(doc.created_at)}</span>
                                </div>
                            </div>
                            <div className="flex items-center gap-1">
                                <button
                                    onClick={() => router.push(`/documents/${doc.id}`)}
                                    className="rounded-lg p-2 text-text-muted transition-colors hover:bg-surface-overlay hover:text-accent-text"
                                    aria-label="Info"
                                >
                                    <Info className="h-4 w-4" />
                                </button>
                                <button
                                    onClick={() => handleDownload(doc.id)}
                                    className="rounded-lg p-2 text-text-muted transition-colors hover:bg-surface-overlay hover:text-accent-text"
                                    aria-label="Download"
                                >
                                    <Download className="h-4 w-4" />
                                </button>
                                <button
                                    onClick={() => handleDelete(doc.id)}
                                    className="rounded-lg p-2 text-text-muted transition-colors hover:bg-danger-muted hover:text-danger"
                                    aria-label="Delete"
                                >
                                    <Trash2 className="h-4 w-4" />
                                </button>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
