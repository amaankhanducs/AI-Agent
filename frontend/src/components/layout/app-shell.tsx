"use client";

import { useEffect, useState, type ReactNode } from "react";
import { useRouter } from "next/navigation";
import { Sidebar } from "./sidebar";
import { useAuthStore } from "@/lib/stores/auth-store";
import { useUIStore } from "@/lib/stores/ui-store";
import { cn } from "@/lib/utils";
import { Spinner } from "@/components/ui/skeleton";

export function AppShell({ children }: { children: ReactNode }) {
    const { isAuthenticated, hydrate } = useAuthStore();
    const { sidebarOpen } = useUIStore();
    const router = useRouter();
    const [hydrated, setHydrated] = useState(false);

    useEffect(() => {
        hydrate();
        setHydrated(true);
    }, [hydrate]);

    useEffect(() => {
        if (hydrated && !isAuthenticated) {
            router.push("/login");
        }
    }, [hydrated, isAuthenticated, router]);

    if (!hydrated) {
        return (
            <div className="flex h-screen items-center justify-center bg-surface">
                <Spinner className="h-8 w-8" />
            </div>
        );
    }

    if (!isAuthenticated) return null;

    return (
        <div className="min-h-screen bg-surface">
            <Sidebar />
            <main
                className={cn(
                    "min-h-screen transition-all duration-300",
                    sidebarOpen ? "ml-64" : "ml-[72px]",
                )}
            >
                <div className="p-6">{children}</div>
            </main>
        </div>
    );
}
