import type { Config } from "tailwindcss";

const config: Config = {
    content: ["./src/**/*.{ts,tsx}"],
    darkMode: "class",
    theme: {
        extend: {
            colors: {
                surface: {
                    DEFAULT: "#09090b",
                    raised: "#111113",
                    overlay: "#19191d",
                    border: "#27272a",
                    hover: "#1f1f23",
                },
                accent: {
                    DEFAULT: "#d97706",
                    hover: "#f59e0b",
                    muted: "rgba(217, 119, 6, 0.12)",
                    text: "#fbbf24",
                },
                success: { DEFAULT: "#10b981", muted: "rgba(16, 185, 129, 0.12)" },
                warning: { DEFAULT: "#f59e0b", muted: "rgba(245, 158, 11, 0.12)" },
                danger: { DEFAULT: "#ef4444", muted: "rgba(239, 68, 68, 0.12)" },
                text: {
                    primary: "#fafafa",
                    secondary: "#a1a1aa",
                    muted: "#71717a",
                },
            },
            fontFamily: {
                sans: ['"Inter"', "system-ui", "sans-serif"],
                mono: ['"JetBrains Mono"', "monospace"],
            },
            animation: {
                "fade-in": "fadeIn 0.35s ease-out",
                "slide-up": "slideUp 0.35s ease-out",
                "pulse-soft": "pulseSoft 2s ease-in-out infinite",
                "glow": "glow 2s ease-in-out infinite alternate",
            },
            keyframes: {
                fadeIn: { "0%": { opacity: "0" }, "100%": { opacity: "1" } },
                slideUp: {
                    "0%": { opacity: "0", transform: "translateY(10px)" },
                    "100%": { opacity: "1", transform: "translateY(0)" },
                },
                pulseSoft: {
                    "0%, 100%": { opacity: "1" },
                    "50%": { opacity: "0.6" },
                },
                glow: {
                    "0%": { boxShadow: "0 0 12px rgba(217, 119, 6, 0.15)" },
                    "100%": { boxShadow: "0 0 24px rgba(217, 119, 6, 0.25)" },
                },
            },
        },
    },
    plugins: [],
};

export default config;
