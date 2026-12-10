import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'
import { fileURLToPath } from 'node:url'

const port = process.env.PSMR_API_PORT ?? '8000'
if (!/^[1-9]\d{0,4}$/.test(port) || Number(port) > 65535) {
  throw new Error('PSMR_API_PORT must be a port between 1 and 65535')
}

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { '/api': `http://127.0.0.1:${port}` },
  },
  test: {
    environment: 'jsdom',
    unstubGlobals: true,
    coverage: {
      provider: 'v8',
      reporter: ['text', ['lcov', { projectRoot: fileURLToPath(new URL('../', import.meta.url)) }]],
      reportsDirectory: 'coverage',
      include: ['src/**/*.{ts,tsx}'],
    },
  },
})
