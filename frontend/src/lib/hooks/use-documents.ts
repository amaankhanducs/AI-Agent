import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { documentsApi } from "@/lib/api/documents";

export const documentKeys = {
    all: ["documents"] as const,
    lists: () => [...documentKeys.all, "list"] as const,
    list: (agentId?: string) =>
        [...documentKeys.lists(), agentId] as const,
};

export function useDocuments(agentId?: string) {
    return useQuery({
        queryKey: documentKeys.list(agentId),
        queryFn: () => documentsApi.list(agentId),
        enabled: !!agentId,
    });
}

export function useUploadDocument() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: ({
            agentId,
            file,
        }: {
            agentId: string;
            file: File;
        }) => documentsApi.upload(agentId, file),
        onSuccess: (_, variables) => {
            queryClient.invalidateQueries({
                queryKey: documentKeys.list(variables.agentId),
            });
        },
    });
}

export function useDeleteDocument() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (id: number) => documentsApi.remove(id),
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: documentKeys.lists() });
        },
    });
}

export function useDownloadDocument() {
    return useMutation({
        mutationFn: (id: number) => documentsApi.getDownloadUrl(id),
    });
}
