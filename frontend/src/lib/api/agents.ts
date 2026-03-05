import { api } from "@/lib/api-client";
import type {
    Agent,
    AgentSettings,
    AgentWithSettings,
    CreateAgentRequest,
    LLMProvidersResponse,
    UpdateAgentRequest,
    UpdateAgentSettingsRequest,
} from "@/lib/types";

export const agentsApi = {
    list: () =>
        api.get<Agent[]>("/agents"),

    getDetails: (agentId: string) =>
        api.get<AgentWithSettings>(`/agents/${agentId}`),

    create: (data: CreateAgentRequest) =>
        api.post<AgentWithSettings>("/agents", data),

    update: (agentId: string, data: UpdateAgentRequest) =>
        api.put<Agent>(`/agents/${agentId}`, data),

    updateSettings: (agentId: string, data: UpdateAgentSettingsRequest) =>
        api.put<AgentSettings>(`/agents/${agentId}/settings`, data),

    getSettings: (agentId: string) =>
        api.get<AgentSettings>(`/agents/${agentId}/settings`),

    remove: (agentId: string) =>
        api.delete<void>(`/agents/${agentId}`),

    getLLMProviders: () =>
        api.get<LLMProvidersResponse>("/llm-providers"),
};
