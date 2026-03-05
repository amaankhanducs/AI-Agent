"use client";

import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Download, Trash2, FileText } from "lucide-react";
import { Card, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { PageLoader } from "@/components/ui/skeleton";
import { documentsApi } from "@/lib/api/documents";
import { useUIStore } from "@/lib/stores/ui-store";
import { formatBytes, formatDate } from "@/lib/utils";

export default function DocumentInfoPage() {
    const { id } = useParams<{ id: string }>();
    const router = useRouter();
    const { addToast } = useUIStore();

    const documentId = Number(id);

    const { data: doc, isLoading } = useQuery({
        queryKey: ["document", documentId],
        queryFn: () => documentsApi.get(documentId),
        enabled: Number.isFinite(documentId),
    });

    if (isLoading) return <PageLoader />;
    if (!doc) return null;

    const download = async () => {
        try {
            const { url } = await documentsApi.getDownloadUrl(doc.id);
            window.open(url, "_blank");
        } catch {
            addToast("error", "Failed to generate download link");
        }
    };

    const remove = async () => {
        if (!confirm("Delete this document?")) return;
        try {
            await documentsApi.remove(doc.id);
            addToast("success", "Document deleted");
            router.push("/documents");
        } catch {
            addToast("error", "Failed to delete document");
        }
    };

    const vec = doc.vectorization_status ?? "not_applicable";
    const vecVariant =
        vec === "success" ? "success" : vec === "failed" ? "danger" : vec === "empty_content" ? "warning" : "default";

    return (
        <div className="space-y-6">
            <div className="flex items-center gap-3">
                <Link
                    href="/documents"
                    className="rounded-lg p-2 text-text-muted transition-colors hover:bg-surface-overlay hover:text-text-primary"
                    aria-label="Back"
                >
                    <ArrowLeft className="h-5 w-5" />
                </Link>
                <h1 className="text-2xl font-bold text-text-primary">Document Info</h1>
            </div>

            <Card>
                <div className="mb-4 flex items-center gap-2">
                    <FileText className="h-4 w-4 text-accent-text" />
                    <CardTitle>Details</CardTitle>
                </div>

                <div className="space-y-3">
                    <div className="flex items-center justify-between gap-3">
                        <div className="min-w-0">
                            <p className="truncate text-sm font-semibold text-text-primary">
                                {doc.file_name}
                            </p>
                            <p className="text-xs text-text-muted">
                                {formatBytes(doc.file_size)} • {doc.mime_type}
                            </p>
                        </div>
                        <Badge variant={vecVariant as any}>{vec}</Badge>
                    </div>

                    <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
                        <div className="rounded-lg border border-surface-border bg-surface-overlay p-3">
                            <p className="text-xs text-text-muted">Agent ID</p>
                            <p className="mt-1 font-mono text-xs text-text-primary">{doc.agent_id}</p>
                        </div>
                        <div className="rounded-lg border border-surface-border bg-surface-overlay p-3">
                            <p className="text-xs text-text-muted">Uploaded</p>
                            <p className="mt-1 text-xs text-text-primary">{formatDate(doc.created_at)}</p>
                        </div>
                    </div>

                    <div className="flex flex-wrap gap-3 pt-2">
                        <Button variant="secondary" icon={<Download className="h-4 w-4" />} onClick={download}>
                            Download
                        </Button>
                        <Button variant="danger" icon={<Trash2 className="h-4 w-4" />} onClick={remove}>
                            Delete
                        </Button>
                    </div>
                </div>
            </Card>
        </div>
    );
}

