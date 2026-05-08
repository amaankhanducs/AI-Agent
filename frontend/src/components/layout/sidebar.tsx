"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
    LayoutDashboard,
    Bot,
    MessageSquare,
    FileText,
    Settings,
    LogOut,
    ChevronLeft,
    Hexagon,
    Plug,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuthStore } from "@/lib/stores/auth-store";
import { useUIStore } from "@/lib/stores/ui-store";

const navItems = [
    { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
    { href: "/agents", label: "Agents", icon: Bot },
    { href: "/chat", label: "Chat", icon: MessageSquare },
    { href: "/mcp", label: "MCP Tools", icon: Plug },
    { href: "/documents", label: "Documents", icon: FileText },
    { href: "/settings", label: "Settings", icon: Settings },
];

export function Sidebar() {
    const pathname = usePathname();
    const router = useRouter();
    const { sidebarOpen, toggleSidebar } = useUIStore();
    const { user, logout } = useAuthStore();

    const handleLogout = () => {
        logout();
        router.push("/login");
    };

    return (
        <aside
            className={cn(
                "fixed left-0 top-0 z-40 flex h-screen flex-col border-r border-surface-border bg-surface transition-all duration-300",
                sidebarOpen ? "w-64" : "w-[72px]",
            )}
        >
            <div className="flex h-16 items-center gap-3 border-b border-surface-border px-4">
                <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl gold-gradient shadow-lg shadow-accent/20">
                    <Hexagon className="h-5 w-5 text-white" />
                </div>
                {sidebarOpen && (
                    <span className="text-lg font-bold tracking-tight text-text-primary">
                        AI Agent
                    </span>
                )}
                <button
                    onClick={toggleSidebar}
                    className={cn(
                        "ml-auto rounded-lg p-1.5 text-text-muted transition-all hover:bg-surface-overlay hover:text-text-primary",
                        !sidebarOpen && "mx-auto ml-0 rotate-180",
                    )}
                    aria-label="Toggle sidebar"
                >
                    <ChevronLeft className="h-4 w-4" />
                </button>
            </div>

            <nav className="flex-1 space-y-1 overflow-y-auto p-3">
                {navItems.map((item) => {
                    const active = pathname.startsWith(item.href);
                    return (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={cn(
                                "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200",
                                active
                                    ? "bg-accent-muted text-accent-text glow-accent"
                                    : "text-text-secondary hover:bg-surface-overlay hover:text-text-primary",
                                !sidebarOpen && "justify-center px-2",
                            )}
                        >
                            <item.icon className="h-5 w-5 shrink-0" />
                            {sidebarOpen && <span>{item.label}</span>}
                        </Link>
                    );
                })}
            </nav>

            <div className="border-t border-surface-border p-3">
                {sidebarOpen && user && (
                    <div className="mb-2 rounded-xl bg-surface-overlay p-3">
                        <p className="truncate text-sm font-medium text-text-primary">
                            {user.full_name}
                        </p>
                        <p className="truncate text-xs text-text-muted">{user.email}</p>
                    </div>
                )}
                <button
                    onClick={handleLogout}
                    className={cn(
                        "flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-text-secondary transition-colors hover:bg-danger-muted hover:text-danger",
                        !sidebarOpen && "justify-center px-2",
                    )}
                >
                    <LogOut className="h-5 w-5 shrink-0" />
                    {sidebarOpen && <span>Logout</span>}
                </button>
            </div>
        </aside>
    );
}
