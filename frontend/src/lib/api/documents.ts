import { api } from "@/lib/api-client";
import type { Document, DocumentListResponse } from "@/lib/types";

export const documentsApi = {
    get: (documentId: number) =>
        api.get<Document>(`/document/${documentId}`),

    upload: (agentId: string, file: File, description = "") => {
        const formData = new FormData();
        formData.append("file", file);
        formData.append("agent_id", agentId);
        formData.append("description", description);
        return api.upload<Document>("/document/upload", formData);
    },

    list: (agentId?: string) => {
        const params = new URLSearchParams();
        if (agentId) params.set("agent_id", agentId);
        const qs = params.toString();
        return api.get<DocumentListResponse>(
            `/documents${qs ? `?${qs}` : ""}`,
        );
    },

    getDownloadUrl: (documentId: number) =>
        api.get<{ url: string; expires_in: number }>(
            `/document/download?document_id=${documentId}`,
        ),

    remove: (documentId: number) =>
        api.delete<void>(`/document/${documentId}`),
};
