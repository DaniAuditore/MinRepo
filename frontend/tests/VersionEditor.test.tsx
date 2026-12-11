import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'
import { TagCatalog, VersionEditor } from '../src/features/records/VersionEditor'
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

it('reloads the current version after a conflict without treating the old draft as saved', async () => {
  let number = 2
  const path = '/api/versions/v1/work'
  stubApi(
    on('GET', path, () => ({ body: { version_id: 'v1', number, content: { summary: `Resumen ${number}` } } })),
    on('GET', '/api/tags', { body: [] }),
    on('PUT', path, () => {
      number = 3
      return { status: 409, body: { detail: { message: 'Otro usuario guardó una revisión' } } }
    }),
  )
  render(<VersionEditor versionId="v1" />)
  fireEvent.change(await screen.findByLabelText('Resumen'), { target: { value: 'Edición local' } })
  fireEvent.click(screen.getByRole('button', { name: 'Guardar revisión' }))
  expect((await screen.findByRole('alert')).textContent).toBe('Otro usuario guardó una revisión')
  expect((screen.getByLabelText('Resumen') as HTMLTextAreaElement).value).toBe('Edición local')
  expect(screen.queryByText(/guardada\./)).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Recargar revisión' }))
  expect((await screen.findByLabelText('Resumen') as HTMLTextAreaElement).value).toBe('Resumen 3')
  expect(screen.queryByRole('alert')).toBeNull()
})

it('includes a reason for a non-applicable vote and clears current vote fields under consensus', async () => {
  const path = '/api/versions/v1/work'
  const draft = { version_id: 'v1', number: 1, content: {} }
  const calls = stubApi(
    on('GET', path, { body: draft }),
    on('GET', '/api/tags', { body: [] }),
    on('PUT', path, { status: 422, body: { detail: { message: 'Revise los datos' } } }),
  )
  render(<VersionEditor versionId="v1" />)
  fireEvent.change(await screen.findByLabelText('Adopción'), { target: { value: 'Votación' } })
  fireEvent.change(screen.getByLabelText('Voto de Chile'), { target: { value: 'No aplica' } })
  fireEvent.change(screen.getByLabelText('Motivo del voto no aplicable'), { target: { value: 'Acta sintética' } })
  fireEvent.click(screen.getByRole('button', { name: 'Guardar revisión' }))
  expect((await screen.findByRole('alert')).textContent).toBe('Revise los datos')
  fireEvent.change(screen.getByLabelText('Adopción'), { target: { value: 'Consenso' } })
  expect(screen.queryByLabelText('Voto de Chile')).toBeNull()
  fireEvent.click(screen.getByRole('button', { name: 'Guardar revisión' }))
  expect((await screen.findByRole('alert')).textContent).toBe('Revise los datos')
  const writes = calls.filter((call) => call.method === 'PUT')
  expect(writes[0].body).toMatchObject({ changes: { adoption: 'Votación', chile_vote: 'No aplica', vote_reason: 'Acta sintética' } })
  expect(writes[1].body).toMatchObject({ changes: { adoption: 'Consenso', chile_vote: null, vote_reason: null } })
})

it('adds a catalog tag only after confirmation and keeps the text when the server rejects it', async () => {
  let attempt = 0
  const calls = stubApi(
    on('GET', '/api/tags', { body: [{ id: 't1', name: 'Agua' }] }),
    on('POST', '/api/tags', () => attempt++ === 0
      ? { status: 409, body: { detail: { message: 'Ya existe una etiqueta' } } }
      : { status: 201, body: { id: 't2', name: 'Salud' } }),
  )
  render(<TagCatalog />)
  expect(await screen.findByText('Agua')).toBeTruthy()
  const name = screen.getByLabelText('Nombre de etiqueta') as HTMLInputElement
  const submit = screen.getByRole('button', { name: 'Crear etiqueta' })
  fireEvent.change(name, { target: { value: 'Agua' } })
  fireEvent.click(submit)
  expect((await screen.findByRole('alert')).textContent).toBe('Ya existe una etiqueta')
  expect(name.value).toBe('Agua')
  fireEvent.change(name, { target: { value: 'Salud' } })
  fireEvent.click(submit)
  expect(await screen.findByText('Salud')).toBeTruthy()
  expect(name.value).toBe('')
  expect(calls.filter((call) => call.method === 'POST').map((call) => call.body)).toEqual([
    { name: 'Agua' }, { name: 'Salud' },
  ])
})
