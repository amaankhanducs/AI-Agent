"use client";

import { X, CheckCircle, AlertCircle, Info } from "lucide-react";
import { useUIStore } from "@/lib/stores/ui-store";
import { cn } from "@/lib/utils";

const icons = {
    success: CheckCircle,
    error: AlertCircle,
    info: Info,
};

const styles = {
    success: "border-success/30 bg-success-muted text-success",
    error: "border-danger/30 bg-danger-muted text-danger",
    info: "border-accent/30 bg-accent-muted text-accent-text",
};

export function ToastContainer() {
    const { toasts, removeToast } = useUIStore();

    if (toasts.length === 0) return null;

    return (
        <div className="fixed bottom-4 right-4 z-[100] flex flex-col gap-2">
            {toasts.map((toast) => {
                const Icon = icons[toast.type];
                return (
                    <div
                        key={toast.id}
                        className={cn(
                            "flex items-center gap-3 rounded-xl border px-4 py-3 shadow-xl animate-slide-up",
                            styles[toast.type],
                        )}
                    >
                        <Icon className="h-4 w-4 shrink-0" />
                        <p className="text-sm font-medium">{toast.message}</p>
                        <button
                            onClick={() => removeToast(toast.id)}
                            className="ml-2 shrink-0 rounded-md p-0.5 opacity-60 hover:opacity-100 transition"
                            aria-label="Dismiss"
                        >
                            <X className="h-3.5 w-3.5" />
                        </button>
                    </div>
                );
            })}
        </div>
    );
}
