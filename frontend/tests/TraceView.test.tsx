import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'
import { on, stubApi } from './support/fetch'

afterEach(() => { cleanup(); vi.unstubAllGlobals() })

it('shows object history to staff without exposing the global audit view', async () => {
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: { id: 'f1', identifier: 'F1', role: 'Funcionario', active: true } }),
    on('GET', '/api/resolutions', { body: [{ id: 'r1', name: 'Derecho al agua', versions: [] }] }),
    on('GET', '/api/history/resolution/r1', { body: {
      next_before: null,
      events: [{ id: 23, actor: 'D1', occurred_at: '2026-12-10T17:00:00Z',
        object_type: 'resolution_version', object_id: 'v1', action: 'resolution_version.edited',
        reason: 'Corrección verificada', changes: { revision: 2 } }],
    } }),
  )
  render(<App />)
  fireEvent.click(await screen.findByRole('button', { name: 'Trazabilidad' }))
  await screen.findByRole('option', { name: 'Derecho al agua' })
  fireEvent.change(screen.getByLabelText('Resolución o versión'), { target: { value: 'resolution/r1' } })
  fireEvent.click(screen.getByRole('button', { name: 'Consultar historial' }))
  expect(await screen.findByText('Corrección verificada')).toBeTruthy()
  expect(screen.queryByRole('heading', { name: 'Auditoría global' })).toBeNull()
  expect(calls.some((call) => call.url === '/api/history/resolution/r1')).toBe(true)
})
