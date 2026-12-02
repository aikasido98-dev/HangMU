import { defineConfig, globalIgnores } from 'eslint/config';
import nextVitals from 'eslint-config-next/core-web-vitals';
import nextTypescript from 'eslint-config-next/typescript';

export default defineConfig([
  ...nextVitals,
  ...nextTypescript,
  {
    rules: {
      // Posts, comments and names are shown as plain text (12 R1, 03 §3.10).
      'react/no-danger': 'error',
    },
  },
  globalIgnores(['.next/**', 'next-env.d.ts', 'public/sw.js', 'playwright-report/**', 'test-results/**']),
]);
