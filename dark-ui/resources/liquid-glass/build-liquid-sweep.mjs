#!/usr/bin/env node
/**
 * Compiles `src/lib/liquid-glass/theme-sweep-standalone.ts` (including the real
 * MIT WebGL2 `<GlassActionButton>` and bidirectional `THEME_TURN` curtain) into
 * `public/vendor/liquid-sweep.mjs` so `public/design-system.html` shares 100% of
 * the exact production WebGL2 engine with zero code duplication.
 */
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import react from '@vitejs/plugin-react'
import { build } from 'vite'

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')

await build({
  root,
  configFile: false,
  publicDir: false,
  logLevel: 'warn',
  plugins: [react()],
  define: {
    'process.env.NODE_ENV': JSON.stringify('production'),
  },
  build: {
    emptyOutDir: false,
    outDir: path.join(root, 'public/vendor'),
    minify: true,
    sourcemap: false,
    lib: {
      entry: path.join(root, 'src/lib/liquid-glass/theme-sweep-standalone.ts'),
      formats: ['es'],
      fileName: () => 'liquid-sweep.mjs',
    },
  },
})

console.log('[build:liquid-sweep] built public/vendor/liquid-sweep.mjs')
