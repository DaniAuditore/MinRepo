import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'
import { on, stubApi } from './support/fetch'

afterEach(() => { cleanup(); vi.unstubAllGlobals() })

it('saves the assigned draft with its expected revision and selected tags', async () => {
  const task = { id: 't1', title: 'Completar ficha', state: 'En curso', assignee_id: 'a1', version_id: 'v1' }
  const draft = { version_id: 'v1', number: 2, content: { summary: 'Borrador' } }
  const tag = { id: 'tag-1', name: 'Agua' }
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: { id: 'a1', identifier: 'A1', role: 'ACADE', active: true } }),
    on('GET', '/api/tasks', { body: [task] }),
    on('GET', '/api/tasks/t1', { body: { task, history: [] } }),
    on('GET', '/api/versions/v1/work', { body: draft }),
    on('GET', '/api/tags', { body: [tag] }),
    on('PUT', '/api/versions/v1/work', { body: { ...draft, number: 3, content: { summary: 'Resumen nuevo', tags: [tag] } } }),
  )
  render(<App />)
  fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Completar ficha' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Editar versión asignada' }))
  const summary = await screen.findByLabelText('Resumen')
  expect((summary as HTMLTextAreaElement).value).toBe('Borrador')
  fireEvent.change(summary, { target: { value: 'Resumen nuevo' } })
  fireEvent.click(screen.getByRole('checkbox', { name: 'Agua' }))
  fireEvent.click(screen.getByRole('button', { name: 'Guardar revisión' }))
  expect(await screen.findByText('Revisión 3 guardada.')).toBeTruthy()
  expect(calls.find((call) => call.method === 'PUT')?.body).toMatchObject({
    expected_revision: 2, changes: { summary: 'Resumen nuevo', tag_ids: ['tag-1'] },
  })
})
