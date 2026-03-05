import { cn } from "@/lib/utils";

type BadgeVariant = "default" | "success" | "warning" | "danger" | "accent";

interface BadgeProps {
    variant?: BadgeVariant;
    children: React.ReactNode;
    className?: string;
    dot?: boolean;
}

const variantStyles: Record<BadgeVariant, string> = {
    default: "bg-surface-overlay text-text-secondary border-surface-border",
    success: "bg-success-muted text-success border-success/20",
    warning: "bg-warning-muted text-warning border-warning/20",
    danger: "bg-danger-muted text-danger border-danger/20",
    accent: "bg-accent-muted text-accent-text border-accent/20",
};

export function Badge({
    variant = "default",
    children,
    className,
    dot,
}: BadgeProps) {
    return (
        <span
            className={cn(
                "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium",
                variantStyles[variant],
                className,
            )}
        >
            {dot && (
                <span
                    className={cn("h-1.5 w-1.5 rounded-full", {
                        "bg-text-secondary": variant === "default",
                        "bg-success": variant === "success",
                        "bg-warning": variant === "warning",
                        "bg-danger": variant === "danger",
                        "bg-accent": variant === "accent",
                    })}
                />
            )}
            {children}
        </span>
    );
}
