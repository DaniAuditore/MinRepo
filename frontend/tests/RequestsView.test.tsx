import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, it } from 'vitest'
import { RequestsView } from '../src/features/records/RequestsView'
import { type Call, on, stubApi } from './support/fetch'

afterEach(cleanup)

const Q1 = {
  id: 'q1',
  author_id: 'f1',
  name: 'Ensayo Salud',
  item: 'III',
  context: 'Seguimiento académico',
  reference: 'SIM/REF/1',
  year: null,
  session_id: null,
  status: 'Pendiente',
  revision: 1,
}
const S25 = {
  id: 's25', kind: 'Ordinaria', number: 1, year: 2025, topic: null,
  date_status: 'Confirmadas', starts_on: '2025-04-01', ends_on: '2025-04-05', revision: 1,
}
const sessions2025 = on('GET', '/api/cdh-sessions?year=2025', { body: [S25] })

function change(label: string, value: string, scope: HTMLElement = document.body) {
  fireEvent.change(within(scope).getByLabelText(label), { target: { value } })
}

function fillRequest(reference = 'SIM/REF/1') {
  change('Nombre', 'Ensayo Salud')
  change('Ítem', 'III')
  change('Contexto', 'Seguimiento académico')
  change('Referencia', reference)
}

const posts = (calls: Call[], url: string) => calls.filter((c) => c.method === 'POST' && c.url === url)

it('CP-04-01: submits a request with an operation key and lists it as pending', async () => {
  let created = false
  const calls = stubApi(
    on('GET', '/api/classification-requests', () => ({ body: created ? [Q1] : [] })),
    on('POST', '/api/classification-requests', () => {
      created = true
      return { status: 201, body: Q1 }
    }),
  )
  render(<RequestsView />)
  fillRequest()
  fireEvent.click(screen.getByRole('button', { name: 'Enviar solicitud' }))
  await screen.findByText(/Ensayo Salud · ítem III · Pendiente/)
  const [post] = posts(calls, '/api/classification-requests')
  expect(post.body).toMatchObject({
    name: 'Ensayo Salud', item: 'III', context: 'Seguimiento académico',
    reference: 'SIM/REF/1', year: null, session_id: null,
  })
  expect(String((post.body as { operation_key: string }).operation_key)).toMatch(/^[0-9a-f-]{36}$/)
})

it('CP-04-02: shows the missing reference and keeps the form', async () => {
  stubApi(
    on('GET', '/api/classification-requests', { body: [] }),
    on('POST', '/api/classification-requests', {
      status: 422, body: { detail: { message: 'Datos incompletos o incompatibles', fields: { reference: 'Indique la referencia' } } },
    }),
  )
  render(<RequestsView />)
  fillRequest('')
  fireEvent.click(screen.getByRole('button', { name: 'Enviar solicitud' }))
  await screen.findByText('Indique la referencia')
  expect((screen.getByLabelText('Nombre') as HTMLInputElement).value).toBe('Ensayo Salud')
})

it('retries an uncertain submission with the same operation key', async () => {
  let attempts = 0
  const calls = stubApi(
    on('GET', '/api/classification-requests', { body: [] }),
    on('POST', '/api/classification-requests', () => (++attempts === 1 ? { status: 500, body: {} } : { status: 200, body: Q1 })),
  )
  render(<RequestsView />)
  fillRequest()
  fireEvent.click(screen.getByRole('button', { name: 'Enviar solicitud' }))
  await screen.findByText('No se pudo confirmar la operación; consulte antes de reintentar')
  fireEvent.click(screen.getByRole('button', { name: 'Enviar solicitud' }))
  await waitFor(() => expect(posts(calls, '/api/classification-requests')).toHaveLength(2))
  const [first, second] = posts(calls, '/api/classification-requests')
  expect((second.body as { operation_key: string }).operation_key).toBe(
    (first.body as { operation_key: string }).operation_key,
  )
})

it('CP-04-04: corrects a returned request sending the expected revision', async () => {
  const returned = { ...Q1, status: 'Devuelta' }
  const calls = stubApi(
    on('GET', '/api/classification-requests', { body: [returned] }),
    on('PUT', '/api/classification-requests/q1', { body: { ...Q1, reference: 'SIM/REF/3', revision: 2 } }),
  )
  render(<RequestsView />)
  fireEvent.click(await screen.findByRole('button', { name: 'Corregir Ensayo Salud' }))
  expect((screen.getByLabelText('Referencia') as HTMLInputElement).value).toBe('SIM/REF/1')
  change('Referencia', 'SIM/REF/3')
  fireEvent.click(screen.getByRole('button', { name: 'Reenviar corrección' }))
  await waitFor(() => expect(calls.some((c) => c.method === 'PUT')).toBe(true))
  expect(calls.find((c) => c.method === 'PUT')?.body).toMatchObject({ reference: 'SIM/REF/3', expected_revision: 1 })
})

it('CP-05-01: Dirección approves fixing sensitivity, year and session', async () => {
  const calls = stubApi(
    on('GET', '/api/classification-requests', { body: [Q1] }),
    sessions2025,
    on('POST', '/api/classification-requests/q1/decision', {
      body: { request: { ...Q1, status: 'Aprobada' }, resolution_id: 'r1', version_id: 'v1', replayed: false },
    }),
  )
  render(<RequestsView />)
  fireEvent.click(await screen.findByRole('button', { name: 'Decidir Ensayo Salud' }))
  const panel = screen.getByRole('group', { name: 'Decisión de Dirección' })
  change('Sensibilidad', 'baja', panel)
  change('Año del período', '2025', panel)
  await within(panel).findByRole('option', { name: 'Ordinaria 01/2025' })
  change('Sesión del período', 's25', panel)
  fireEvent.click(within(panel).getByRole('button', { name: 'Aprobar' }))
  await screen.findByText('Solicitud aprobada: resolución y primera versión Editable creadas.')
  expect(posts(calls, '/api/classification-requests/q1/decision')[0].body).toEqual({
    decision: 'aprobar', expected_revision: 1, observation: null,
    sensitivity: 'baja', year: 2025, session_id: 's25',
  })
})

it('CP-05-02: a return without observation shows the server requirement', async () => {
  stubApi(
    on('GET', '/api/classification-requests', { body: [Q1] }),
    on('POST', '/api/classification-requests/q1/decision', {
      status: 422, body: { detail: { message: 'Datos incompletos o incompatibles', fields: { observation: 'La observación es obligatoria' } } },
    }),
  )
  render(<RequestsView />)
  fireEvent.click(await screen.findByRole('button', { name: 'Decidir Ensayo Salud' }))
  fireEvent.click(screen.getByRole('button', { name: 'Devolver' }))
  const requirement = await screen.findByText('La observación es obligatoria')
  expect(requirement.textContent).toBe('La observación es obligatoria')
  expect(screen.queryByText('Solicitud devuelta.')).toBeNull()
})

it('shows the authentication requirement when the API rejects the session', async () => {
  stubApi(on('GET', '/api/classification-requests', { status: 401, body: { detail: { message: 'Autenticación requerida' } } }))
  render(<RequestsView />)
  const denial = await screen.findByText('Autenticación requerida')
  expect(denial.textContent).toBe('Autenticación requerida')
  expect(screen.queryByRole('button', { name: 'Decidir Ensayo Salud' })).toBeNull()
})
