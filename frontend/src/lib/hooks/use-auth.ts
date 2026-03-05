import { useMutation, useQueryClient } from "@tanstack/react-query";
import { authApi } from "@/lib/api/auth";
import { useAuthStore } from "@/lib/stores/auth-store";
import type { LoginRequest, RegisterRequest } from "@/lib/types";

export function useLogin() {
    const { setAuth } = useAuthStore();
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (data: LoginRequest) => authApi.login(data),
        onSuccess: (data) => {
            setAuth(data.user, data.token);
            queryClient.clear(); // Clear any stale data from previous user
        },
    });
}

export function useRegister() {
    const { setAuth } = useAuthStore();
    const queryClient = useQueryClient();

    return useMutation({
        mutationFn: (data: RegisterRequest) => authApi.register(data),
        onSuccess: async (data) => {
            // Auto-login after register
            // The API returns the user but not always the token depending on implementation,
            // but our authApi.register returns User. We need to login to get token.
            // However, previous implementation of page.tsx did manual login.
            // Let's assume we maintain the flow of the page: register -> login.
            // Or if the backend returns token on register (some do), we use that.
            // Checking `auth.ts`, register returns `User`. So we still need to login.
            // We'll leave the composition to the component or do it here.
            // For now, simple mutation is enough.
        },
    });
}

export function useLogout() {
    const { logout } = useAuthStore();
    const queryClient = useQueryClient();

    return () => {
        logout();
        queryClient.clear();
    };
}
