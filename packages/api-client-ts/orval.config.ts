// Orval generates the client, the TanStack Query hooks and the Zod schemas from the contract
// (ADR-007). Nobody edits the output; `hangmu-dev gen --check` sets HM_CLIENT_OUT to compare a
// fresh copy with the committed one.
import { defineConfig } from 'orval';

const contract = '../../contracts/openapi/hangmu.v1.yaml';
const out = process.env.HM_CLIENT_OUT ?? 'src';

export default defineConfig({
  hangmu: {
    input: { target: contract },
    output: {
      mode: 'tags-split',
      target: `${out}/endpoints`,
      schemas: `${out}/model`,
      client: 'react-query',
      httpClient: 'fetch',
      // The browser only talks to the BFF, which adds the session (DEC-067 item 3).
      baseUrl: '/bff/api/v1',
      clean: true,
      // Every call goes through one fetch: CSRF, step-up, errors (fetch/index.ts). A package
      // name, not a path, so the import is the same wherever `gen --check` writes.
      override: { mutator: { path: '@hangmu/api-fetch', name: 'hmFetch' } },
    },
  },
  hangmuZod: {
    input: { target: contract },
    output: {
      mode: 'tags-split',
      target: `${out}/zod`,
      client: 'zod',
      fileExtension: '.zod.ts',
      clean: true,
    },
  },
});
