import { api } from "@/lib/api-client";
import type { CreateSessionRequest, Session, SessionListResponse } from "@/lib/types";

export const sessionsApi = {
    create: (data: CreateSessionRequest) =>
        api.post<Session>("/session", data),

    list: (agentId?: string) => {
        const params = new URLSearchParams();
        if (agentId) params.set("agent_id", agentId);
        const qs = params.toString();
        return api.get<SessionListResponse>(
            `/sessions${qs ? `?${qs}` : ""}`,
        );
    },

    getWithMessages: (sessionId: string, cursor?: string, limit = 50) => {
        const params = new URLSearchParams();
        if (cursor) params.set("message_cursor", cursor);
        params.set("message_limit", String(limit));
        return api.get<{
            session: Session;
            messages: import("@/lib/types").Message[];
            next_cursor: string | null;
        }>(`/session/${sessionId}?${params.toString()}`);
    },

    updateStatus: (sessionId: string, status: string) =>
        api.patch<Session>(`/session/${sessionId}/status`, { status }),
};
