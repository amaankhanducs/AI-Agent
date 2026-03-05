/* ─────────────────────────────────────────────────────────────────────
   Centralized API client — fetch wrapper with JWT injection,
   error normalization, and automatic retry.
   ───────────────────────────────────────────────────────────────────── */

import type { ApiErrorResponse } from "@/lib/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const API_PREFIX = "/api/v1";

export class ApiClientError extends Error {
    constructor(
        public code: string,
        message: string,
        public status: number,
    ) {
        super(message);
        this.name = "ApiClientError";
    }
}

function getAuthToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("auth_token");
}

async function request<T>(
    endpoint: string,
    options: RequestInit = {},
    retries = 2,
): Promise<T> {
    const url = `${API_BASE}${API_PREFIX}${endpoint}`;
    const token = getAuthToken();

    const headers: Record<string, string> = {
        ...(options.headers as Record<string, string>),
    };

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    if (!(options.body instanceof FormData)) {
        headers["Content-Type"] = "application/json";
    }

    const response = await fetch(url, {
        ...options,
        headers,
    });

    if (!response.ok) {
        if (response.status === 401 && typeof window !== "undefined") {
            localStorage.removeItem("auth_token");
            localStorage.removeItem("auth_user");
            window.location.href = "/login";
            throw new ApiClientError("UNAUTHORIZED", "Session expired", 401);
        }

        if (retries > 0 && response.status >= 500) {
            await new Promise((r) => setTimeout(r, 1000));
            return request<T>(endpoint, options, retries - 1);
        }

        let errorData: ApiErrorResponse | null = null;
        try {
            errorData = await response.json();
        } catch {
            /* empty — non-JSON error */
        }

        const code = errorData?.error?.code || `HTTP_${response.status}`;
        const message =
            errorData?.error?.message || response.statusText || "Request failed";

        throw new ApiClientError(code, message, response.status);
    }

    if (response.status === 204) return undefined as T;

    return response.json() as Promise<T>;
}

export const api = {
    get: <T>(endpoint: string) => request<T>(endpoint, { method: "GET" }),

    post: <T>(endpoint: string, body?: unknown) =>
        request<T>(endpoint, {
            method: "POST",
            body: body ? JSON.stringify(body) : undefined,
        }),

    put: <T>(endpoint: string, body?: unknown) =>
        request<T>(endpoint, {
            method: "PUT",
            body: body ? JSON.stringify(body) : undefined,
        }),

    patch: <T>(endpoint: string, body?: unknown) =>
        request<T>(endpoint, {
            method: "PATCH",
            body: body ? JSON.stringify(body) : undefined,
        }),

    delete: <T>(endpoint: string) => request<T>(endpoint, { method: "DELETE" }),

    upload: <T>(endpoint: string, formData: FormData) =>
        request<T>(endpoint, {
            method: "POST",
            body: formData,
        }),
};
