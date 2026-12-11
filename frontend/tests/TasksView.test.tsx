import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'
import { on, stubApi } from './support/fetch'

afterEach(() => { cleanup(); vi.unstubAllGlobals() })

it('presents assigned work and records progress through the backend', async () => {
  const task = { id: 't1', title: 'Completar ficha', description: 'Revisar campos', state: 'En curso', assignee_id: 'a1' }
  const detail = { task, history: [{
    actor: 'A1', action: 'task.progress', occurred_at: '2026-12-10T14:00:00Z', reason: 'Revisé los campos',
  }] }
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: { id: 'a1', identifier: 'A1', role: 'ACADE', active: true } }),
    on('GET', '/api/tasks', { body: [task] }),
    on('GET', '/api/tasks/t1', { body: detail }),
    on('POST', '/api/tasks/t1/progress', { body: task, status: 201 }),
  )
  render(<App />)
  fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Completar ficha' }))
  fireEvent.change(await screen.findByLabelText('Avance'), { target: { value: 'Revisé los campos' } })
  fireEvent.click(screen.getByRole('button', { name: 'Registrar avance' }))
  expect(await screen.findByText('Avance registrado.')).toBeTruthy()
  expect(calls.some((call) => call.method === 'POST' && call.url === '/api/tasks/t1/progress')).toBe(true)
})
