import { cn } from "@/lib/utils";

export function Skeleton({ className }: { className?: string }) {
    return (
        <div
            className={cn(
                "animate-pulse-soft rounded-lg bg-surface-overlay",
                className,
            )}
        />
    );
}

export function Spinner({ className }: { className?: string }) {
    return (
        <svg
            className={cn("h-5 w-5 animate-spin text-accent", className)}
            viewBox="0 0 24 24"
            fill="none"
        >
            <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
            />
            <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
            />
        </svg>
    );
}

export function PageLoader() {
    return (
        <div className="flex h-64 items-center justify-center">
            <Spinner className="h-8 w-8" />
        </div>
    );
}

export function EmptyState({
    icon,
    title,
    description,
    action,
}: {
    icon: React.ReactNode;
    title: string;
    description: string;
    action?: React.ReactNode;
}) {
    return (
        <div className="flex flex-col items-center justify-center py-16 text-center">
            <div className="mb-4 rounded-2xl bg-surface-overlay p-4 text-text-muted">
                {icon}
            </div>
            <h3 className="mb-1 text-lg font-semibold text-text-primary">{title}</h3>
            <p className="mb-6 max-w-sm text-sm text-text-secondary">{description}</p>
            {action}
        </div>
    );
}
