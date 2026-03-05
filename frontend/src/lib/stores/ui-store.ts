import { create } from "zustand";

interface Toast {
    id: string;
    type: "success" | "error" | "info";
    message: string;
}

interface UIState {
    sidebarOpen: boolean;
    toasts: Toast[];
    toggleSidebar: () => void;
    setSidebarOpen: (open: boolean) => void;
    addToast: (type: Toast["type"], message: string) => void;
    removeToast: (id: string) => void;
}

let toastCounter = 0;

export const useUIStore = create<UIState>((set) => ({
    sidebarOpen: true,
    toasts: [],

    toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
    setSidebarOpen: (open) => set({ sidebarOpen: open }),

    addToast: (type, message) => {
        const id = `toast-${++toastCounter}`;
        set((s) => ({ toasts: [...s.toasts, { id, type, message }] }));
        setTimeout(() => {
            set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) }));
        }, 5000);
    },

    removeToast: (id) =>
        set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) })),
}));
