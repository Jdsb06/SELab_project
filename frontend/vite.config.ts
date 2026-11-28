import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";
export default defineConfig({
    base: "/app/",
    plugins: [react()],
    test: {
        environment: "jsdom",
        setupFiles: ["./src/setup.ts"],
        include: ["src/**/*.test.{ts,tsx}"],
        coverage: {
            provider: "v8",
            include: ["src/**/*.{ts,tsx}"],
            exclude: ["src/main.tsx", "src/generated.ts", "src/setup.ts"],
            thresholds: {
                lines: 85,
                statements: 85,
                functions: 85,
                branches: 85,
            },
        },
    },
});
