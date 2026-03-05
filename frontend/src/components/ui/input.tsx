"use client";

import React from "react";
import { cn } from "@/lib/utils";

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
    label?: string;
    error?: string;
    icon?: React.ReactNode;
}

export const Input = React.forwardRef<HTMLInputElement, InputProps>(
    ({ label, error, icon, className, id, ...props }, ref) => {
        const inputId = id || label?.toLowerCase().replace(/\s/g, "-");
        return (
            <div className="space-y-1.5">
                {label && (
                    <label
                        htmlFor={inputId}
                        className="block text-sm font-medium text-text-secondary"
                    >
                        {label}
                    </label>
                )}
                <div className="relative">
                    {icon && (
                        <span className="absolute left-3 top-1/2 -translate-y-1/2 text-text-muted">
                            {icon}
                        </span>
                    )}
                    <input
                        ref={ref}
                        id={inputId}
                        className={cn(
                            "flex h-10 w-full rounded-lg border border-surface-border bg-surface-raised px-3 py-2 text-sm text-text-primary",
                            "placeholder:text-text-muted",
                            "focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20",
                            "transition-colors duration-200",
                            "disabled:cursor-not-allowed disabled:opacity-50",
                            icon && "pl-10",
                            error && "border-danger focus:border-danger focus:ring-danger/20",
                            className,
                        )}
                        {...props}
                    />
                </div>
                {error && (
                    <p className="text-xs text-danger">{error}</p>
                )}
            </div>
        );
    },
);

Input.displayName = "Input";

interface TextareaProps
    extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
    label?: string;
    error?: string;
}

export const Textarea = React.forwardRef<HTMLTextAreaElement, TextareaProps>(
    ({ label, error, className, id, ...props }, ref) => {
        const inputId = id || label?.toLowerCase().replace(/\s/g, "-");
        return (
            <div className="space-y-1.5">
                {label && (
                    <label
                        htmlFor={inputId}
                        className="block text-sm font-medium text-text-secondary"
                    >
                        {label}
                    </label>
                )}
                <textarea
                    ref={ref}
                    id={inputId}
                    className={cn(
                        "flex min-h-[80px] w-full rounded-lg border border-surface-border bg-surface-raised px-3 py-2 text-sm text-text-primary",
                        "placeholder:text-text-muted",
                        "focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20",
                        "transition-colors duration-200 resize-none",
                        "disabled:cursor-not-allowed disabled:opacity-50",
                        error && "border-danger focus:border-danger focus:ring-danger/20",
                        className,
                    )}
                    {...props}
                />
                {error && (
                    <p className="text-xs text-danger">{error}</p>
                )}
            </div>
        );
    },
);

Textarea.displayName = "Textarea";
