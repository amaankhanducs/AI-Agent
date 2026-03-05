import { create } from "zustand";
import type { User } from "@/lib/types";

interface AuthState {
    user: User | null;
    token: string | null;
    isAuthenticated: boolean;
    setAuth: (user: User, token: string) => void;
    logout: () => void;
    hydrate: () => void;
}

export const useAuthStore = create<AuthState>((set) => ({
    user: null,
    token: null,
    isAuthenticated: false,

    setAuth: (user: User, token: string) => {
        try {
            localStorage.setItem("auth_token", token);
            localStorage.setItem("auth_user", JSON.stringify(user));
        } catch (e) {
            console.error("Failed to persist auth:", e);
        }
        set({ user, token, isAuthenticated: true });
    },

    logout: () => {
        localStorage.removeItem("auth_token");
        localStorage.removeItem("auth_user");
        set({ user: null, token: null, isAuthenticated: false });
    },

    hydrate: () => {
        const token = localStorage.getItem("auth_token");
        const userStr = localStorage.getItem("auth_user");
        if (token && userStr) {
            try {
                const user = JSON.parse(userStr) as User;
                set({ user, token, isAuthenticated: true });
            } catch {
                localStorage.removeItem("auth_token");
                localStorage.removeItem("auth_user");
            }
        }
    },
}));
