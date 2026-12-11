import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'
import type { Account } from '../src/features/identity/account'
import { TagsView } from '../src/features/versions/TagsView'
import { VersionEditor } from '../src/features/versions/VersionEditor'
import type { VersionDetail } from '../src/api/versions'
import { type Call, on, stubApi } from './support/fetch'

// CU-08 (RF-08, CP-08-01..06, RN-07). The network is stubbed; access, state
// and conflicts are always decided by the server reply.

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const D1: Account = { id: 'd1', identifier: 'D1', role: 'Dirección', active: true }
const F1: Account = { id: 'f1', identifier: 'F1', role: 'Funcionario', active: true }
const AGUA = { id: 'agua', name: 'Agua' }
const URL = '/api/versions/v25'

function version(overrides: Partial<VersionDetail> = {}): VersionDetail {
  return {
    id: 'v25', resolution_id: 'rb', resolution_name: 'Ensayo Agua', item: 'III',
    year: 2025, session_label: 'Ordinaria 01/2025', work_state: 'Editable',
    revision: 1, content: {}, tags: [], author_identifier: 'D1',
    saved_at: '2026-12-10T12:00:00Z',
    history: [{ number: 1, author_identifier: 'D1', created_at: '2026-12-10T12:00:00Z' }],
    editable_by_me: true, ...overrides,
  }
}

const r2 = (content: VersionDetail['content'], tags = [] as VersionDetail['tags']) =>
  version({
    revision: 2, content, tags, author_identifier: 'F1',
    history: [
      { number: 1, author_identifier: 'D1', created_at: '2026-12-10T12:00:00Z' },
      { number: 2, author_identifier: 'F1', created_at: '2026-12-10T13:00:00Z' },
    ],
  })

const tags = on('GET', '/api/tags', { body: [AGUA] })
const puts = (calls: Call[]) => calls.filter((c) => c.method === 'PUT' && c.url === `${URL}/content`)

function change(label: string, value: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } })
}

it('CP-08-01: saves the summary on r1 and shows the new revision by F1', async () => {
  let current = version()
  const calls = stubApi(
    tags,
    on('GET', URL, () => ({ body: current })),
    on('PUT', `${URL}/content`, (call) => {
      current = r2((call.body as { content: VersionDetail['content'] }).content)
      return { body: current }
    }),
  )
  render(<VersionEditor versionId="v25" />)
  expect(await screen.findByRole('heading', { name: 'Ficha de Ensayo Agua 2025 · Ordinaria 01/2025' })).toBeTruthy()
  expect(screen.getByText('Editable · revisión 1 · D1')).toBeTruthy()
  change('Resumen', 'Resumen corregido de ensayo')
  fireEvent.click(screen.getByRole('button', { name: 'Guardar revisión' }))
  expect(await screen.findByText('Editable · revisión 2 · F1')).toBeTruthy()
  const [save] = puts(calls)
  expect(save.body).toMatchObject({
    expected_revision: 1,
    content: { resumen: 'Resumen corregido de ensayo', adopcion: null, voto: null },
    tag_ids: [],
  })
  expect((save.body as { operation_key: string }).operation_key).toMatch(/^[0-9a-f-]{36}$/)
  expect(screen.getByText(/r2 · F1/)).toBeTruthy()
  expect(screen.getByText(/r1 · D1/)).toBeTruthy()
})

it('CP-08-02: a conflict keeps the proposal, does not overwrite and reloads on demand', async () => {
  let current = version()
  stubApi(
    tags,
    on('GET', URL, () => ({ body: current })),
    on('PUT', `${URL}/content`, () => {
      current = r2({ resumen: 'Uno' })
      return { status: 409, body: { detail: { message: 'La ficha cambió desde que se abrió (revisión 2); consulte la versión actual antes de guardar' } } }
    }),
  )
  render(<VersionEditor versionId="v25" />)
  await screen.findByText('Editable · revisión 1 · D1')
  change('Resumen', 'Dos')
  fireEvent.click(screen.getByRole('button', { name: 'Guardar revisión' }))
  expect((await screen.findByRole('alert')).textContent).toContain('La ficha cambió')
  expect((screen.getByLabelText('Resumen') as HTMLTextAreaElement).value).toBe('Dos')
  fireEvent.click(screen.getByRole('button', { name: 'Cargar versión actual' }))
  expect(await screen.findByText('Editable · revisión 2 · F1')).toBeTruthy()
  expect((screen.getByLabelText('Resumen') as HTMLTextAreaElement).value).toBe('Uno')
})

it('CP-08-03: without an active task the record is read-only', async () => {
  const calls = stubApi(tags, on('GET', URL, { body: version({ editable_by_me: false }) }))
  render(<VersionEditor versionId="v25" />)
  expect(await screen.findByText(/Solo lectura/)).toBeTruthy()
  expect(screen.queryByRole('button', { name: 'Guardar revisión' })).toBeNull()
  expect((screen.getByLabelText('Resumen') as HTMLTextAreaElement).disabled).toBe(true)
  expect(puts(calls)).toHaveLength(0)
})

it('F1: field errors are shown, the data kept and the same key reused', async () => {
  let attempts = 0
  const calls = stubApi(
    tags,
    on('GET', URL, { body: version() }),
    on('PUT', `${URL}/content`, (call) => {
      attempts += 1
      if (attempts === 1) {
        return { status: 422, body: { detail: { message: 'Datos incompletos o incompatibles', fields: { voto_motivo: 'No aplica exige el motivo de la no participación' } } } }
      }
      return { body: r2((call.body as { content: VersionDetail['content'] }).content) }
    }),
  )
  render(<VersionEditor versionId="v25" />)
  await screen.findByText('Editable · revisión 1 · D1')
  change('Adopción', 'Votación')
  change('Voto de Chile', 'No aplica')
  fireEvent.click(screen.getByRole('button', { name: 'Guardar revisión' }))
  expect(await screen.findByText('No aplica exige el motivo de la no participación')).toBeTruthy()
  change('Motivo de No aplica', 'Chile no participó')
  fireEvent.click(screen.getByRole('button', { name: 'Guardar revisión' }))
  await screen.findByText('Editable · revisión 2 · F1')
  const [first, second] = puts(calls)
  expect((first.body as { operation_key: string }).operation_key).toBe(
    (second.body as { operation_key: string }).operation_key,
  )
  expect(second.body).toMatchObject({
    content: { adopcion: 'Votación', voto: 'No aplica', voto_motivo: 'Chile no participó' },
  })
})

it('RN-07: the vote is offered only with Votación and the reason only with No aplica', async () => {
  stubApi(tags, on('GET', URL, { body: version() }))
  render(<VersionEditor versionId="v25" />)
  await screen.findByText('Editable · revisión 1 · D1')
  expect((screen.getByLabelText('Voto de Chile') as HTMLSelectElement).disabled).toBe(true)
  expect(screen.queryByLabelText('Motivo de No aplica')).toBeNull()
  change('Adopción', 'Votación')
  expect((screen.getByLabelText('Voto de Chile') as HTMLSelectElement).disabled).toBe(false)
  change('Voto de Chile', 'No aplica')
  expect(screen.getByLabelText('Motivo de No aplica')).toBeTruthy()
})

it('CP-08-05: applies the existing Agua tag to the working revision', async () => {
  const calls = stubApi(
    tags,
    on('GET', URL, { body: version() }),
    on('PUT', `${URL}/content`, () => ({ body: r2({}, [AGUA]) })),
  )
  render(<VersionEditor versionId="v25" />)
  const group = await screen.findByRole('group', { name: 'Etiquetas' })
  fireEvent.click(await within(group).findByRole('checkbox', { name: 'Agua' }))
  fireEvent.click(screen.getByRole('button', { name: 'Guardar revisión' }))
  await screen.findByText('Editable · revisión 2 · F1')
  expect(puts(calls)[0].body).toMatchObject({ tag_ids: ['agua'] })
  expect((within(group).getByRole('checkbox', { name: 'Agua' }) as HTMLInputElement).checked).toBe(true)
})

it('RF-08.2: an earlier revision can be consulted', async () => {
  stubApi(
    tags,
    on('GET', URL, { body: r2({ resumen: 'Uno' }) }),
    on('GET', `${URL}/revisions/1`, {
      body: { number: 1, content: { resumen: 'Inicial' }, tags: [], author_identifier: 'D1', created_at: '2026-12-10T12:00:00Z' },
    }),
  )
  render(<VersionEditor versionId="v25" />)
  fireEvent.click(await screen.findByRole('button', { name: 'Ver r1' }))
  expect(await screen.findByText(/Resumen: Inicial/)).toBeTruthy()
})

it('CP-08-04: Dirección creates Salud and it is listed for selection', async () => {
  let catalog = [AGUA]
  const calls = stubApi(
    on('GET', '/api/tags', () => ({ body: catalog })),
    on('POST', '/api/tags', (call) => {
      const name = (call.body as { name: string }).name
      if (name.toLowerCase() === 'agua') {
        return { status: 409, body: { detail: { message: 'La etiqueta ya existe en el catálogo' } } }
      }
      catalog = [...catalog, { id: 'salud', name }]
      return { status: 201, body: { id: 'salud', name } }
    }),
  )
  render(<TagsView account={D1} />)
  await screen.findByText('Agua')
  change('Nueva etiqueta', 'agua')
  fireEvent.click(screen.getByRole('button', { name: 'Crear etiqueta' }))
  expect((await screen.findByRole('alert')).textContent).toContain('ya existe')
  change('Nueva etiqueta', 'Salud')
  fireEvent.click(screen.getByRole('button', { name: 'Crear etiqueta' }))
  expect(await screen.findByText('Salud')).toBeTruthy()
  expect(calls.filter((c) => c.method === 'POST')).toHaveLength(2)
})

it('CP-08-06: a funcionario sees the catalog without a creation form', async () => {
  stubApi(on('GET', '/api/tags', { body: [AGUA] }))
  render(<TagsView account={F1} />)
  expect(await screen.findByText('Agua')).toBeTruthy()
  expect(screen.queryByLabelText('Nueva etiqueta')).toBeNull()
  expect(screen.getByText(/Solo Dirección mantiene el catálogo/)).toBeTruthy()
})

it('CU-08 step 1: opens the assigned version from its task and the Etiquetas section', async () => {
  const task = {
    id: 't-f', title: 'Completar ficha', description: 'Revisar campos del período',
    priority: 'alta', due_date: null, assignee_id: 'f1', assignee_role: 'Funcionario',
    assignee_identifier: 'F1', object_type: 'version', object_id: 'v25',
    status: 'En curso', revision: 1, created_by: 'd1',
  }
  stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: F1 }),
    on('GET', '/api/tasks/candidates', { body: [] }),
    on('GET', '/api/resolutions', { body: [] }),
    on('GET', '/api/tasks', { body: [task] }),
    on('GET', '/api/tasks/t-f', {
      body: { ...task, assignments: [], status_changes: [], progress: [] },
    }),
    tags,
    on('GET', URL, { body: version() }),
  )
  render(<App />)
  fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
  fireEvent.click(await screen.findByRole('button', { name: /Completar ficha · F1 · En curso/ }))
  fireEvent.click(await screen.findByRole('button', { name: 'Abrir ficha' }))
  expect(await screen.findByRole('heading', { name: 'Ficha de Ensayo Agua 2025 · Ordinaria 01/2025' })).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Etiquetas' }))
  expect(await screen.findByRole('heading', { level: 1, name: 'Catálogo de etiquetas' })).toBeTruthy()
  await waitFor(() => expect(screen.getByText('Agua')).toBeTruthy())
})
