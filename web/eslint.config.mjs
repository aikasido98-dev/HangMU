import { defineConfig, globalIgnores } from 'eslint/config';
import nextVitals from 'eslint-config-next/core-web-vitals';
import nextTypescript from 'eslint-config-next/typescript';

export default defineConfig([
  ...nextVitals,
  ...nextTypescript,
  {
    rules: {
      // UGC is shown as plain text in the admin (HM-ADM-514, 03 §3.10).
      'react/no-danger': 'error',
    },
  },
  globalIgnores(['.next/**', 'next-env.d.ts']),
]);
