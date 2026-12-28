// web/vitest.config.mts
import { fileURLToPath } from 'node:url';
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

const webDir = fileURLToPath(new URL('.', import.meta.url));
const repoDir = fileURLToPath(new URL('..', import.meta.url));

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { '@': webDir },
    dedupe: [
      'react',
      'react-dom',
      '@testing-library/react',
      '@testing-library/dom',
      '@testing-library/jest-dom',
      'vitest',
    ],
  },
  server: { fs: { allow: [repoDir] } },
  test: {
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./vitest.setup.ts'],
    dir: repoDir,
    include: ['tests/web/**/*.test.{ts,tsx}'],
    passWithNoTests: true,
  },
});
