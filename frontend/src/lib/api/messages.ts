import { api } from "@/lib/api-client";
import type {
    ConversationResponse,
    Feedback,
    Message,
    SendMessageRequest,
    SubmitFeedbackRequest,
} from "@/lib/types";

export const messagesApi = {
    send: (data: SendMessageRequest) =>
        api.post<Message>("/message/send-message", data),

    getConversation: (conversationId: string, cursor?: string, limit = 50) => {
        const params = new URLSearchParams();
        if (cursor) params.set("cursor", cursor);
        params.set("limit", String(limit));
        return api.get<ConversationResponse>(
            `/conversation/${conversationId}?${params.toString()}`,
        );
    },

    submitFeedback: (data: SubmitFeedbackRequest) =>
        api.post<Feedback>("/message/feedback", data),

    getFeedback: (messageId: number) =>
        api.get<Feedback | null>(`/message/feedback/${messageId}`),
};
