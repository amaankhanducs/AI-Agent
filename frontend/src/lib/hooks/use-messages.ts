import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { messagesApi } from "@/lib/api/messages";
import type { SendMessageRequest, SubmitFeedbackRequest } from "@/lib/types";
import { sessionKeys } from "./use-sessions";

export const messageKeys = {
    all: ["messages"] as const,
    history: (conversationId: string) =>
        [...messageKeys.all, "history", conversationId] as const,
};

export function useMessageHistory(conversationId: string) {
    return useQuery({
        queryKey: messageKeys.history(conversationId),
        queryFn: () => messagesApi.getConversation(conversationId),
        enabled: !!conversationId,
    });
}

export function useSendMessage() {
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (data: SendMessageRequest) => messagesApi.send(data),
        onSuccess: (_, variables) => {
            // Invalidate the session details because it contains the message list
            queryClient.invalidateQueries({ queryKey: sessionKeys.detail(variables.session_id) });
            // Also invalidate specific history query if used
            queryClient.invalidateQueries({
                queryKey: messageKeys.history(variables.conversation_id),
            });
        },
    });
}

export function useSubmitFeedback() {
    return useMutation({
        mutationFn: (data: SubmitFeedbackRequest) => messagesApi.submitFeedback(data),
    });
}
