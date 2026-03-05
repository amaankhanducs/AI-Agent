import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { agentsApi } from "@/lib/api/agents";
import type { CreateAgentRequest, UpdateAgentSettingsRequest } from "@/lib/types";

export const agentKeys = {
    all: ["agents"] as const,
    lists: () => [...agentKeys.all, "list"] as const,
    list: () => [...agentKeys.lists(), "current-user"] as const,
    details: () => [...agentKeys.all, "detail"] as const,
    detail: (id: string) => [...agentKeys.details(), id] as const,
    providers: ["llm-providers"] as const,
};

export function useAgents() {
    return useQuery({
        queryKey: agentKeys.list(),
        queryFn: () => agentsApi.list(),
    });
}

export function useAgentDetails(agentId: string) {
    return useQuery({
        queryKey: agentKeys.detail(agentId),
        queryFn: () => agentsApi.getDetails(agentId),
        enabled: !!agentId,
    });
}

export function useCreateAgent() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (data: CreateAgentRequest) => agentsApi.create(data),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: agentKeys.lists() });
        },
    });
}

export function useUpdateAgentSettings() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: ({
            agentId,
            fullUpdate,
        }: {
            agentId: string;
            fullUpdate: UpdateAgentSettingsRequest;
        }) => agentsApi.updateSettings(agentId, fullUpdate),
        onSuccess: (_, variables) => {
            queryClient.invalidateQueries({ queryKey: agentKeys.detail(variables.agentId) });
        },
    });
}

export function useUpdateAgent() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: ({
            agentId,
            data,
        }: {
            agentId: string;
            data: { name?: string; description?: string };
        }) => agentsApi.update(agentId, data),
        onSuccess: (_, variables) => {
            queryClient.invalidateQueries({ queryKey: agentKeys.detail(variables.agentId) });
            queryClient.invalidateQueries({ queryKey: agentKeys.lists() });
        },
    });
}

export function useDeleteAgent() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (agentId: string) => agentsApi.remove(agentId),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: agentKeys.lists() });
        },
    });
}

export function useLLMProviders() {
    return useQuery({
        queryKey: agentKeys.providers,
        queryFn: () => agentsApi.getLLMProviders(),
    });
}
