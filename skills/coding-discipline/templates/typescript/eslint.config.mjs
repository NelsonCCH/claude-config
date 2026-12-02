// Strict lint for a new TypeScript project (.mjs so it loads without "type": "module"). Needs: npm i -D eslint typescript typescript-eslint
// The edit_check hook runs this on each edited file. Inline disable comments are ignored on purpose:
// a rule that does not fit is changed here, in a visible commit, never silenced in the code.
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["dist/**", "build/**", "node_modules/**", "*.config.*"] },
  ...tseslint.configs.strictTypeChecked,
  {
    languageOptions: { parserOptions: { projectService: true, tsconfigRootDir: import.meta.dirname } },
    linterOptions: { noInlineConfig: true, reportUnusedDisableDirectives: "error" },
    rules: {
      "@typescript-eslint/no-explicit-any": "error",
      "@typescript-eslint/ban-ts-comment": "error",
    },
  },
);
