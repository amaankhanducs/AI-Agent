import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { sessionsApi } from "@/lib/api/sessions";
import type { CreateSessionRequest } from "@/lib/types";

export const sessionKeys = {
    all: ["sessions"] as const,
    lists: () => [...sessionKeys.all, "list"] as const,
    list: (agentId?: string) => [...sessionKeys.lists(), agentId ?? "all"] as const,
    details: () => [...sessionKeys.all, "detail"] as const,
    detail: (sessionId: string) => [...sessionKeys.details(), sessionId] as const,
};

export function useSessions(agentId?: string) {
    return useQuery({
        queryKey: sessionKeys.list(agentId),
        queryFn: () => sessionsApi.list(agentId),
    });
}

export function useSessionDetails(sessionId: string) {
    return useQuery({
        queryKey: sessionKeys.detail(sessionId),
        queryFn: () => sessionsApi.getWithMessages(sessionId),
        enabled: !!sessionId,
    });
}

export function useCreateSession() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (data: CreateSessionRequest) => sessionsApi.create(data),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: sessionKeys.lists() });
        },
    });
}

export function useUpdateSessionStatus() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: ({
            sessionId,
            status,
        }: {
            sessionId: string;
            status: string;
        }) => sessionsApi.updateStatus(sessionId, status),
        onSuccess: (_, variables) => {
            queryClient.invalidateQueries({ queryKey: sessionKeys.detail(variables.sessionId) });
            queryClient.invalidateQueries({ queryKey: sessionKeys.lists() });
        },
    });
}
