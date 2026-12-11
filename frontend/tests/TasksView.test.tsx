import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'
import { on, stubApi } from './support/fetch'

afterEach(() => { cleanup(); sessionStorage.clear(); vi.unstubAllGlobals() })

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

it('reuses the progress key after an uncertain result and starts a new operation after success', async () => {
  const task = { id: 't1', title: 'Completar ficha', state: 'En curso', assignee_id: 'a1' }
  const path = '/api/tasks/t1/progress'
  let attempt = 0
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: { id: 'a1', identifier: 'A1', role: 'ACADE', active: true } }),
    on('GET', '/api/tasks', { body: [task] }),
    on('GET', '/api/tasks/t1', { body: { task, history: [] } }),
    on('POST', path, () => {
      if (attempt++ === 0) throw new TypeError('Connection lost')
      return { body: task, status: 200 }
    }),
  )
  render(<App />)
  fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Completar ficha' }))
  const note = await screen.findByLabelText('Avance')
  const submit = screen.getByRole('button', { name: 'Registrar avance' })
  fireEvent.change(note, { target: { value: 'Revisé los campos' } })
  fireEvent.click(submit)
  expect((await screen.findByRole('alert')).textContent).toContain('No se pudo confirmar')
  fireEvent.click(submit)
  expect(await screen.findByText('Avance registrado.')).toBeTruthy()
  fireEvent.change(note, { target: { value: 'Revisé los campos' } })
  fireEvent.click(submit)
  expect(await screen.findByText('Avance registrado.')).toBeTruthy()

  const keys = calls.filter((call) => call.url === path).map((call) => call.headers.get('Idempotency-Key'))
  expect(keys).toHaveLength(3)
  expect(String(keys[0])).toMatch(/^[0-9a-f-]{36}$/)
  expect(keys[1]).toBe(keys[0])
  expect(String(keys[2])).toMatch(/^[0-9a-f-]{36}$/)
  expect(keys[2]).not.toBe(keys[0])
})

it('retries a committed advance after reload without recording it twice', async () => {
  const task = { id: 't1', title: 'Completar ficha', state: 'En curso', assignee_id: 'a1' }
  const path = '/api/tasks/t1/progress'
  const committed = new Set<string | null>()
  const note = 'Revisé los campos'
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: { id: 'a1', identifier: 'A1', role: 'ACADE', active: true } }),
    on('GET', '/api/tasks', { body: [task] }),
    on('GET', '/api/tasks/t1', () => ({ body: { task, history: [...committed].map(() => ({
      actor: 'A1', action: 'task.progress', occurred_at: '2026-12-10T14:00:00Z', reason: note,
    })) } })),
    on('POST', path, (call) => {
      const key = call.headers.get('Idempotency-Key')
      if (committed.has(key)) return { body: task, status: 200 }
      committed.add(key)
      if (committed.size === 1) throw new TypeError('Response lost after commit')
      return { body: task, status: 201 }
    }),
  )
  async function openTask() {
    fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
    fireEvent.click(await screen.findByRole('button', { name: 'Completar ficha' }))
    fireEvent.change(await screen.findByLabelText('Avance'), { target: { value: note } })
    fireEvent.click(screen.getByRole('button', { name: /Registrar avance|Reintentar avance/ }))
  }

  const firstPage = render(<App />)
  await openTask()
  expect((await screen.findByRole('alert')).textContent).toContain('No se pudo confirmar')
  const storageValues = Object.values(sessionStorage)
  expect(storageValues.join()).not.toContain(note)
  firstPage.unmount()

  render(<App />)
  await openTask()
  expect(await screen.findByText('Avance registrado.')).toBeTruthy()
  const keys = calls.filter((call) => call.url === path).map((call) => call.headers.get('Idempotency-Key'))
  expect(keys).toHaveLength(2)
  expect(keys[1]).toBe(keys[0])
  expect(committed.size).toBe(1)
  expect(sessionStorage.length).toBe(0)
})

it.each([403, 409, 422, 503])('handles progress response %i without automatically resending', async (status) => {
  const task = { id: 't1', title: 'Completar ficha', state: 'En curso', assignee_id: 'a1' }
  const detailPath = '/api/tasks/t1'
  const path = `${detailPath}/progress`
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: { id: 'a1', identifier: 'A1', role: 'ACADE', active: true } }),
    on('GET', '/api/tasks', { body: [task] }),
    on('GET', detailPath, { body: { task, history: [] } }),
    on('POST', path, { body: { detail: { message: 'Resultado de prueba' } }, status }),
  )
  render(<App />)
  fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
  fireEvent.click(await screen.findByRole('button', { name: task.title }))
  fireEvent.change(await screen.findByLabelText('Avance'), { target: { value: 'Nota de ensayo' } })
  fireEvent.click(screen.getByRole('button', { name: 'Registrar avance' }))
  expect(await screen.findByText('Resultado de prueba')).toBeTruthy()
  expect(calls.filter((call) => call.url === path)).toHaveLength(1)
  expect(sessionStorage.length).toBe(status === 503 ? 1 : 0)
  if (status === 403) expect(screen.queryByLabelText('Detalle de tarea')).toBeNull()
  if (status === 409) {
    expect(calls.filter((call) => call.url === detailPath)).toHaveLength(2)
    expect(screen.getByRole('button', { name: 'Registrar avance' })).toBeTruthy()
  }
})

it('does not offer another account the pending operation after logout', async () => {
  const account = (id: string) => ({ id, identifier: id, role: 'ACADE', active: true })
  let user = account('a1')
  const task = { id: 't1', title: 'Completar ficha', state: 'En curso' }
  const currentDetail = () => ({ body: { task: { ...task, assignee_id: user.id }, history: [] } })
  const path = '/api/tasks/t1/progress'
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', () => ({ body: user })),
    on('POST', '/api/auth/logout', { status: 204 }),
    on('POST', '/api/auth/login', () => { user = account('a2'); return { body: user } }),
    on('GET', '/api/tasks', () => ({ body: [currentDetail().body.task] })),
    on('GET', '/api/tasks/t1', currentDetail),
    on('POST', path, () => {
      if (user.id === 'a1') throw new TypeError('Connection lost')
      return { body: currentDetail().body.task, status: 201 }
    }),
  )
  async function report() {
    fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
    fireEvent.click(await screen.findByRole('button', { name: task.title }))
    fireEvent.change(await screen.findByLabelText('Avance'), { target: { value: 'La misma nota' } })
    fireEvent.click(screen.getByRole('button', { name: 'Registrar avance' }))
  }
  render(<App />)
  await report()
  expect(await screen.findByRole('alert')).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Cerrar sesión' }))
  fireEvent.change(await screen.findByLabelText('Identificador'), { target: { value: 'a2' } })
  fireEvent.change(screen.getByLabelText('Contraseña'), { target: { value: 'test-password' } })
  fireEvent.click(screen.getByRole('button', { name: 'Iniciar sesión' }))
  await report()
  expect(await screen.findByText('Avance registrado.')).toBeTruthy()
  const keys = calls.filter((call) => call.url === path).map((call) => call.headers.get('Idempotency-Key'))
  expect(keys).toHaveLength(2)
  expect(keys[0]).not.toBe(keys[1])
  expect(Object.values(sessionStorage)).toEqual([keys[0]])
})

it('lets a funcionario assign a version to a practitioner with a stable operation key', async () => {
  const task = { id: 't1', title: 'Revisar ficha', state: 'En curso', assignee_id: 'a1' }
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: { id: 'f1', identifier: 'F1', role: 'Funcionario', active: true } }),
    on('GET', '/api/tasks', { body: [] }),
    on('GET', '/api/tasks/assignees', { body: [{ id: 'a1', identifier: 'A1', role: 'ACADE' }] }),
    on('GET', '/api/resolutions', { body: [{ id: 'r1', name: 'Agua', versions: [{ id: 'v1', session_label: 'Ordinaria 01/2025' }] }] }),
    on('POST', '/api/tasks', { body: task, status: 201 }),
  )
  render(<App />)
  fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
  await screen.findByRole('option', { name: 'Agua · Ordinaria 01/2025' })
  fireEvent.change(screen.getByLabelText('Título'), { target: { value: 'Revisar ficha' } })
  fireEvent.change(screen.getByLabelText('Descripción'), { target: { value: 'Completar campos' } })
  fireEvent.change(screen.getByLabelText('Responsable'), { target: { value: 'a1' } })
  fireEvent.change(screen.getByLabelText('Objeto', { exact: true }), { target: { value: 'v1' } })
  fireEvent.click(screen.getByRole('button', { name: 'Asignar tarea' }))
  expect(await screen.findByText('Tarea asignada.')).toBeTruthy()
  expect(calls.find((call) => call.method === 'POST')?.body).toMatchObject({
    operation_key: expect.any(String), version_id: 'v1', assignee_id: 'a1', due_date: null,
  })
})

it('sends an explicit approval only after opening a pending task the funcionario supervises', async () => {
  const task = { id: 't1', title: 'Revisar ficha', state: 'Pendiente de revisión', assignee_id: 'a1', supervisor_id: 'f1' }
  const closed = { ...task, state: 'Completada' }
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', { body: { id: 'f1', identifier: 'F1', role: 'Funcionario', active: true } }),
    on('GET', '/api/tasks', { body: [task] }),
    on('GET', '/api/tasks/assignees', { body: [] }),
    on('GET', '/api/resolutions', { body: [] }),
    on('GET', '/api/tasks/t1', { body: { task, history: [] } }),
    on('POST', '/api/tasks/t1/review', { body: closed }),
  )
  render(<App />)
  fireEvent.click(await screen.findByRole('button', { name: 'Tareas' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Revisar ficha' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Aprobar cierre' }))
  expect(await screen.findByText('Tarea completada.')).toBeTruthy()
  expect(calls.find((call) => call.url === '/api/tasks/t1/review')?.body).toMatchObject({ decision: 'approve' })
})
