import { cleanup, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'

afterEach(cleanup)

it('renders the Phase 00 title and reports liveness from the same-origin API', async () => {
  const http = vi.fn<typeof fetch>().mockResolvedValue(Response.json({ status: 'ok' }))
  vi.stubGlobal('fetch', http)
  render(<App />)

  expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('Infraestructura de la fase 00')
  expect(screen.getByRole('status').textContent).toBe('Comprobando la API…')
  await waitFor(() => expect(screen.getByRole('status').textContent).toBe('API disponible'))
  const [url, options] = http.mock.calls[0]
  expect(url).toBe('/api/health')
  expect(options?.method ?? 'GET').toBe('GET')
})

it.each([
  ['unsuccessful HTTP status', Response.json({ status: 'ok' }, { status: 503 })],
  ['unexpected health value', Response.json({ status: 'unknown' })],
  ['non-JSON body', new Response('Not JSON')],
])('does not report liveness: %s', async (_reason, response) => {
  vi.stubGlobal('fetch', vi.fn().mockResolvedValue(response))
  render(<App />)

  await waitFor(() => expect(screen.getByRole('status').textContent).toBe('API no disponible'))
})

it('reports that the API is unavailable when the health request fails', async () => {
  vi.stubGlobal('fetch', vi.fn<typeof fetch>().mockRejectedValue(new TypeError('Network error')))
  render(<App />)

  await waitFor(() => expect(screen.getByRole('status').textContent).toBe('API no disponible'))
})
