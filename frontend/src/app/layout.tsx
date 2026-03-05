import type { Metadata } from "next";
import { Providers } from "./providers";
import "./globals.css";

export const metadata: Metadata = {
    title: "AI Agent Platform",
    description: "Production-ready multi-tenant AI chatbot system with RAG",
};

export default function RootLayout({
    children,
}: {
    children: React.ReactNode;
}) {
    return (
        <html lang="en" className="dark">
            <body className="min-h-screen">
                <Providers>{children}</Providers>
            </body>
        </html>
    );
}
