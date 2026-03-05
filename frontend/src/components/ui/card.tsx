import { cn } from "@/lib/utils";

interface CardProps {
    children: React.ReactNode;
    className?: string;
    hover?: boolean;
    onClick?: () => void;
}

export function Card({ children, className, hover, onClick }: CardProps) {
    return (
        <div
            className={cn(
                "rounded-xl border border-surface-border bg-surface-raised p-5",
                hover &&
                "cursor-pointer transition-all duration-200 hover:border-accent/30 hover:bg-surface-hover hover:shadow-lg hover:shadow-accent/5",
                className,
            )}
            onClick={onClick}
            role={onClick ? "button" : undefined}
            tabIndex={onClick ? 0 : undefined}
            onKeyDown={
                onClick
                    ? (e) => {
                        if (e.key === "Enter" || e.key === " ") onClick();
                    }
                    : undefined
            }
        >
            {children}
        </div>
    );
}

export function CardHeader({
    children,
    className,
}: {
    children: React.ReactNode;
    className?: string;
}) {
    return (
        <div className={cn("mb-3 flex items-center justify-between", className)}>
            {children}
        </div>
    );
}

export function CardTitle({
    children,
    className,
}: {
    children: React.ReactNode;
    className?: string;
}) {
    return (
        <h3 className={cn("text-sm font-semibold text-text-primary", className)}>
            {children}
        </h3>
    );
}
