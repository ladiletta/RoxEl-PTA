import { defineConfig } from 'vite'
import { svelte } from '@sveltejs/vite-plugin-svelte'
import path from 'path'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [svelte()],
  publicDir: 'static',
  resolve: {
    alias: {
      $lib: path.resolve('./src/lib'),
      $routes: path.resolve('./src/routes'),
      $styles: path.resolve('./src/styles'),
    },
  },
  server: {
    port: 5173,
    open: true,
  },
  // Vitest reuses this config (plugins + the $lib/$routes aliases above).
  // Pure-logic tests only for now — src/lib/*.test.js and the Netlify
  // Function's own test — so no DOM environment is needed. See README → Testing.
  test: {
    environment: 'node',
    include: ['src/**/*.test.js', 'netlify/**/*.test.js'],
  },
})
