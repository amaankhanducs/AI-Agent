"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Hexagon, Mail, Lock, User } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { useUIStore } from "@/lib/stores/ui-store";
import { ApiClientError } from "@/lib/api-client";
import { useLogin, useRegister } from "@/lib/hooks/use-auth";

export default function RegisterPage() {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [fullName, setFullName] = useState("");
    const [error, setError] = useState("");

    const router = useRouter();
    const { addToast } = useUIStore();

    const registerMutation = useRegister();
    const loginMutation = useLogin();

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError("");

        registerMutation.mutate(
            { email, password, full_name: fullName },
            {
                onSuccess: () => {
                    loginMutation.mutate(
                        { email, password },
                        {
                            onSuccess: () => {
                                addToast("success", "Account created successfully!");
                                setTimeout(() => {
                                    router.push("/dashboard");
                                    router.refresh();
                                }, 100);
                            },
                            onError: () => {
                                addToast("info", "Account created! Please sign in.");
                                router.push("/login");
                            }
                        }
                    );
                },
                onError: (err: Error) => {
                    if (err instanceof ApiClientError) {
                        setError(err.message);
                    } else {
                        setError("Registration failed. Please try again.");
                    }
                },
            }
        );
    };

    const loading = registerMutation.isPending || loginMutation.isPending;

    return (
        <div className="flex min-h-screen items-center justify-center bg-surface p-4">
            <div className="w-full max-w-md animate-fade-in">
                <div className="mb-8 flex flex-col items-center">
                    <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl gold-gradient shadow-xl shadow-accent/30 animate-glow">
                        <Hexagon className="h-7 w-7 text-white" />
                    </div>
                    <h1 className="text-2xl font-bold text-text-primary">
                        Create Account
                    </h1>
                    <p className="mt-1 text-sm text-text-secondary">
                        Get started with AI Agent Platform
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
                        label="Full Name"
                        placeholder="John Doe"
                        value={fullName}
                        onChange={(e) => setFullName(e.target.value)}
                        icon={<User className="h-4 w-4" />}
                        required
                    />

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
                        minLength={6}
                    />

                    <Button type="submit" loading={loading} className="w-full">
                        Create Account
                    </Button>

                    <p className="text-center text-sm text-text-secondary">
                        Already have an account?{" "}
                        <Link
                            href="/login"
                            className="font-medium text-accent-text hover:text-accent-hover transition-colors"
                        >
                            Sign in
                        </Link>
                    </p>
                </form>
            </div>
        </div>
    );
}
