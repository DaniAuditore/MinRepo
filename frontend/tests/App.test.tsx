import { cleanup, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

function mockHealth(response: () => Promise<Response>) {
  const http = vi.fn<typeof fetch>((path) =>
    path === '/api/health' ? response() : Promise.resolve(new Response(null, { status: 401 })),
  )
  vi.stubGlobal('fetch', http)
  return http
}

it('renders the Phase 00 title and reports liveness from the same-origin API', async () => {
  const http = mockHealth(async () => Response.json({ status: 'ok' }))
  render(<App />)

  expect(screen.getByRole('heading', { level: 1 }).textContent).toBe('Infraestructura de la fase 00')
  expect(screen.getByRole('status').textContent).toBe('Comprobando la API…')
  await waitFor(() => expect(screen.getByRole('status').textContent).toBe('API disponible'))
  const call = http.mock.calls.find(([url]) => url === '/api/health')
  expect(call).toBeDefined()
  expect(call?.[1]?.method ?? 'GET').toBe('GET')
})

it.each([
  ['unsuccessful HTTP status', Response.json({ status: 'ok' }, { status: 503 })],
  ['unexpected health value', Response.json({ status: 'unknown' })],
  ['non-JSON body', new Response('Not JSON')],
])('does not report liveness: %s', async (_reason, response) => {
  mockHealth(async () => response.clone())
  render(<App />)

  await waitFor(() => expect(screen.getByRole('status').textContent).toBe('API no disponible'))
})

it('reports that the API is unavailable when the health request fails', async () => {
  mockHealth(async () => { throw new TypeError('Network error') })
  render(<App />)

  await waitFor(() => expect(screen.getByRole('status').textContent).toBe('API no disponible'))
})
