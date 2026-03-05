"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Hexagon, Mail, Lock } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useUIStore } from "@/lib/stores/ui-store";
import { ApiClientError } from "@/lib/api-client";
import { useLogin } from "@/lib/hooks/use-auth";

export default function LoginPage() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [error, setError] = useState("");

    const router = useRouter();
    const { addToast } = useUIStore();
    const loginMutation = useLogin();

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");

        loginMutation.mutate(
            { email, password },
            {
                onSuccess: () => {
                    addToast("success", "Welcome back!");
                    router.push("/dashboard");
                },
                onError: (err) => {
                    if (err instanceof ApiClientError) {
                        setError(err.message);
                    } else {
                        setError("Login failed. Please check your credentials.");
                    }
                },
            }
        );
    };

    return (
        <div className="flex min-h-screen items-center justify-center bg-surface p-4">
            <div className="w-full max-w-md animate-fade-in">
                <div className="mb-8 flex flex-col items-center">
                    <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl gold-gradient shadow-xl shadow-accent/30 animate-glow">
                        <Hexagon className="h-7 w-7 text-white" />
                    </div>
                    <h1 className="text-2xl font-bold text-text-primary">Welcome Back</h1>
                    <p className="mt-1 text-sm text-text-secondary">
                        Sign in to your AI Agent Platform
                    </p>
                </div>

                <form
                    onSubmit={handleSubmit}
                    className="space-y-4 rounded-2xl border border-surface-border bg-surface-raised p-6 shadow-xl shadow-black/20"
                >
                    {error && (
                        <div className="rounded-lg border border-danger/30 bg-danger-muted px-4 py-3 text-sm text-danger">
                            {error}
                        </div>
                    )}

                    <Input
                        label="Email"
                        type="email"
                        placeholder="you@example.com"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        icon={<Mail className="h-4 w-4" />}
                        required
                    />

                    <Input
                        label="Password"
                        type="password"
                        placeholder="••••••••"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        icon={<Lock className="h-4 w-4" />}
                        required
                    />

                    <Button type="submit" loading={loginMutation.isPending} className="w-full">
                        Sign In
                    </Button>

                    <p className="text-center text-sm text-text-secondary">
                        {"Don't have an account? "}
                        <Link
                            href="/register"
                            className="font-medium text-accent-text hover:text-accent-hover transition-colors"
                        >
                            Create one
                        </Link>
                    </p>
                </form>
            </div>
        </div>
    );
}
