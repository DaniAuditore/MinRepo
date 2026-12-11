import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'
import type { Task, TaskDetail } from '../src/api/tasks'
import type { Account } from '../src/features/identity/account'
import { TasksView } from '../src/features/tasks/TasksView'
import { type Call, on, stubApi } from './support/fetch'

// CU-18 (RF-18, CP-18-01..04) and CU-19 (RF-19, CP-19-01..05). The network is
// stubbed; every decision comes from the server reply, never from the view.

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

const F1: Account = { id: 'f1', identifier: 'F1', role: 'Funcionario', active: true }
const A1: Account = { id: 'a1', identifier: 'A1', role: 'ACADE', active: true }

const RB = {
  id: 'rb', name: 'Ensayo Agua', item: 'III', context: 'c', reference: 'SIM/REF/2',
  sensitivity: 'baja', lifecycle: 'Activa', locked: false, request_id: null,
  versions: [{ id: 'v25', year: 2025, session_id: 's25', session_label: 'Ordinaria 01/2025', work_state: 'Editable' }],
}
const CANDIDATES = [
  { id: 'a1', identifier: 'A1', role: 'ACADE' },
  { id: 'f1', identifier: 'F1', role: 'Funcionario' },
]

function task(overrides: Record<string, unknown> = {}): Task {
  return {
    id: 't-a', title: 'Completar ficha', description: 'Revisar campos del período',
    priority: 'alta', due_date: null, assignee_id: 'a1', assignee_role: 'ACADE',
    assignee_identifier: 'A1', object_type: 'version', object_id: 'v25',
    status: 'En curso', revision: 1, created_by: 'f1', ...overrides,
  } as Task
}

function detail(overrides: Record<string, unknown> = {}): TaskDetail {
  return {
    ...task(overrides),
    assignments: [{ assignee_id: 'a1', assigned_by: 'f1', assigned_at: '2026-12-10T12:00:00Z' }],
    status_changes: [
      { from_status: null, to_status: 'En curso', actor_id: 'f1', observation: null, changed_at: '2026-12-10T12:00:00Z' },
    ],
    progress: [],
  }
}

const staffSetup = [
  on('GET', '/api/tasks/candidates', { body: CANDIDATES }),
  on('GET', '/api/resolutions', { body: [RB] }),
]

function change(label: string, value: string, scope: HTMLElement = document.body) {
  fireEvent.change(within(scope).getByLabelText(label), { target: { value } })
}

const posts = (calls: Call[], url: string) => calls.filter((c) => c.method === 'POST' && c.url === url)

it('CP-18-01: shows the missing title, then assigns the task and lists it', async () => {
  let created = false
  const calls = stubApi(
    ...staffSetup,
    on('GET', '/api/tasks', () => ({ body: created ? [task()] : [] })),
    on('POST', '/api/tasks', (call) => {
      const body = call.body as { title: string | null }
      if (!body.title) {
        return { status: 422, body: { detail: { message: 'Datos incompletos', fields: { title: 'El título es obligatorio' } } } }
      }
      created = true
      return { status: 201, body: task() }
    }),
  )
  render(<TasksView account={F1} />)
  const form = await screen.findByRole('form', { name: 'Asignar tarea' })
  await within(form).findByRole('option', { name: 'A1 · ACADE' })
  change('Descripción', 'Revisar campos del período', form)
  change('Prioridad', 'alta', form)
  change('Responsable', 'a1', form)
  change('Objeto de trabajo', 'version:v25', form)
  fireEvent.click(within(form).getByRole('button', { name: 'Asignar' }))
  expect(await within(form).findByText('El título es obligatorio')).toBeTruthy()
  expect((within(form).getByLabelText('Descripción') as HTMLTextAreaElement).value).toBe('Revisar campos del período')

  change('Título', 'Completar ficha', form)
  fireEvent.click(within(form).getByRole('button', { name: 'Asignar' }))
  await screen.findByRole('button', { name: /Completar ficha · A1 · En curso/ })
  const [first, second] = posts(calls, '/api/tasks')
  expect(second.body).toMatchObject({
    title: 'Completar ficha', description: 'Revisar campos del período', priority: 'alta',
    assignee_id: 'a1', object_type: 'version', object_id: 'v25', due_date: null,
  })
  const key = (second.body as { operation_key: string }).operation_key
  expect(key).toMatch(/^[0-9a-f-]{36}$/)
  expect((first.body as { operation_key: string }).operation_key).toBe(key)
})

it('CP-18-02: shows the server denial and creates nothing', async () => {
  stubApi(
    ...staffSetup,
    on('GET', '/api/tasks', { body: [] }),
    on('POST', '/api/tasks', {
      status: 403,
      body: { detail: { message: 'Un funcionario solo se autoasigna o asigna a practicantes' } },
    }),
  )
  render(<TasksView account={F1} />)
  const form = await screen.findByRole('form', { name: 'Asignar tarea' })
  await within(form).findByRole('option', { name: 'A1 · ACADE' })
  change('Título', 'Completar ficha', form)
  change('Descripción', 'Revisar campos del período', form)
  change('Prioridad', 'alta', form)
  change('Responsable', 'a1', form)
  change('Objeto de trabajo', 'version:v25', form)
  fireEvent.click(within(form).getByRole('button', { name: 'Asignar' }))
  expect((await screen.findByRole('alert')).textContent).toContain('solo se autoasigna')
  expect(screen.queryByRole('button', { name: /Completar ficha ·/ })).toBeNull()
})

it('CP-18-03 / CP-18-01 step 4: a practicante has no assignment form and reports progress', async () => {
  let current = detail()
  const calls = stubApi(
    on('GET', '/api/tasks', () => ({ body: [task({ status: current.status, revision: current.revision })] })),
    on('GET', '/api/tasks/t-a', () => ({ body: current })),
    on('POST', '/api/tasks/t-a/progress', () => {
      current = {
        ...current, revision: 2,
        progress: [{ note: 'Resumen completado', author_id: 'a1', created_at: '2026-12-10T13:00:00Z' }],
      }
      return { body: task({ revision: 2 }) }
    }),
  )
  render(<TasksView account={A1} />)
  fireEvent.click(await screen.findByRole('button', { name: /Completar ficha · A1 · En curso/ }))
  await screen.findByRole('heading', { name: 'Completar ficha' })
  expect(screen.queryByRole('form', { name: 'Asignar tarea' })).toBeNull()
  expect(calls.some((c) => c.url === '/api/tasks/candidates')).toBe(false)
  expect(screen.queryByRole('button', { name: 'Cerrar tarea' })).toBeNull()

  change('Avance', 'Resumen completado')
  fireEvent.click(screen.getByRole('button', { name: 'Informar avance' }))
  expect(await screen.findByText(/Resumen completado/)).toBeTruthy()
  expect(posts(calls, '/api/tasks/t-a/progress')[0].body).toEqual({
    expected_revision: 1, note: 'Resumen completado',
  })
})

it('CP-19-01: the practicante reports completion and the task waits for review', async () => {
  let current = detail()
  const calls = stubApi(
    on('GET', '/api/tasks', () => ({ body: [task({ status: current.status, revision: current.revision })] })),
    on('GET', '/api/tasks/t-a', () => ({ body: current })),
    on('POST', '/api/tasks/t-a/completion-report', () => {
      current = { ...current, status: 'Pendiente de revisión', revision: 2 }
      return { body: task({ status: 'Pendiente de revisión', revision: 2 }) }
    }),
  )
  render(<TasksView account={A1} />)
  fireEvent.click(await screen.findByRole('button', { name: /Completar ficha · A1 · En curso/ }))
  fireEvent.click(await screen.findByRole('button', { name: 'Reportar término' }))
  expect(await screen.findByText('Estado: Pendiente de revisión')).toBeTruthy()
  expect(posts(calls, '/api/tasks/t-a/completion-report')[0].body).toEqual({ expected_revision: 1 })
  expect(screen.queryByRole('button', { name: 'Reportar término' })).toBeNull()
})

it('CP-19-03 / CP-19-04: returning needs an observation; with it the task goes back', async () => {
  let current = detail({ status: 'Pendiente de revisión', revision: 2 })
  const calls = stubApi(
    ...staffSetup,
    on('GET', '/api/tasks', () => ({ body: [task({ status: current.status, revision: current.revision })] })),
    on('GET', '/api/tasks/t-a', () => ({ body: current })),
    on('POST', '/api/tasks/t-a/review', (call) => {
      const body = call.body as { observation: string | null }
      if (!body.observation) {
        return { status: 422, body: { detail: { message: 'Datos incompletos', fields: { observation: 'La observación es obligatoria para devolver' } } } }
      }
      current = {
        ...current, status: 'En curso', revision: 3,
        status_changes: [...current.status_changes, {
          from_status: 'Pendiente de revisión', to_status: 'En curso', actor_id: 'f1',
          observation: 'Completar resumen', changed_at: '2026-12-10T14:00:00Z',
        }],
      }
      return { body: task({ status: 'En curso', revision: 3 }) }
    }),
  )
  render(<TasksView account={F1} />)
  fireEvent.click(await screen.findByRole('button', { name: /Completar ficha · A1 · Pendiente de revisión/ }))
  fireEvent.click(await screen.findByRole('button', { name: 'Devolver' }))
  expect(await screen.findByText('La observación es obligatoria para devolver')).toBeTruthy()
  expect(screen.getByText('Estado: Pendiente de revisión')).toBeTruthy()

  change('Observación', 'Completar resumen')
  fireEvent.click(screen.getByRole('button', { name: 'Devolver' }))
  expect(await screen.findByText('Estado: En curso')).toBeTruthy()
  expect(screen.getByText(/Completar resumen/)).toBeTruthy()
  const reviews = posts(calls, '/api/tasks/t-a/review')
  expect(reviews[1].body).toEqual({ expected_revision: 2, decision: 'devolver', observation: 'Completar resumen' })
})

it('CP-19-01: the funcionario approves the closure of a practicante task', async () => {
  let current = detail({ status: 'Pendiente de revisión', revision: 2 })
  const calls = stubApi(
    ...staffSetup,
    on('GET', '/api/tasks', () => ({ body: [task({ status: current.status, revision: current.revision })] })),
    on('GET', '/api/tasks/t-a', () => ({ body: current })),
    on('POST', '/api/tasks/t-a/review', () => {
      current = { ...current, status: 'Completada', revision: 3 }
      return { body: task({ status: 'Completada', revision: 3 }) }
    }),
  )
  render(<TasksView account={F1} />)
  fireEvent.click(await screen.findByRole('button', { name: /Completar ficha · A1 · Pendiente de revisión/ }))
  fireEvent.click(await screen.findByRole('button', { name: 'Aprobar cierre' }))
  expect(await screen.findByText('Estado: Completada')).toBeTruthy()
  expect(posts(calls, '/api/tasks/t-a/review')[0].body).toEqual({
    expected_revision: 2, decision: 'aprobar', observation: null,
  })
})

it('CP-19-05: a funcionario closes his own task; a conflict is shown without overwriting', async () => {
  const own = { assignee_id: 'f1', assignee_role: 'Funcionario', assignee_identifier: 'F1' }
  let attempts = 0
  let closed = false
  const calls = stubApi(
    ...staffSetup,
    on('GET', '/api/tasks', { body: [task(own)] }),
    on('GET', '/api/tasks/t-a', () => ({ body: detail({ ...own, status: closed ? 'Completada' : 'En curso' }) })),
    on('POST', '/api/tasks/t-a/close', () => {
      attempts += 1
      if (attempts === 1) {
        return { status: 409, body: { detail: { message: 'La tarea cambió desde que se consultó; actualice y reintente' } } }
      }
      closed = true
      return { body: task({ ...own, status: 'Completada' }) }
    }),
  )
  render(<TasksView account={F1} />)
  fireEvent.click(await screen.findByRole('button', { name: /Completar ficha · F1 · En curso/ }))
  expect(screen.queryByRole('button', { name: 'Reportar término' })).toBeNull()
  fireEvent.click(await screen.findByRole('button', { name: 'Cerrar tarea' }))
  expect((await screen.findByRole('alert')).textContent).toContain('actualice y reintente')
  fireEvent.click(screen.getByRole('button', { name: 'Cerrar tarea' }))
  await waitFor(() => expect(posts(calls, '/api/tasks/t-a/close')).toHaveLength(2))
  expect(await screen.findByText('Estado: Completada')).toBeTruthy()
})

it('opens the Tareas section from the application navigation', async () => {
  stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: F1 }),
    ...staffSetup,
    on('GET', '/api/tasks', { body: [] }),
  )
  render(<App />)
  fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
  expect(await screen.findByRole('heading', { level: 1, name: 'Tareas' })).toBeTruthy()
  expect(await screen.findByText('No hay tareas autorizadas para esta cuenta.')).toBeTruthy()
})
