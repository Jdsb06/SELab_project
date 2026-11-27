import tseslint from "typescript-eslint";
export default tseslint.config(
    { ignores: ["dist/**", "coverage/**", "src/generated.ts"] },
    ...tseslint.configs.recommended,
);
