import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it } from 'vitest'
import { SessionsView } from '../src/features/sessions/SessionsView'
import { on, stubApi } from './support/fetch'

afterEach(cleanup)

const S26 = {
  id: 's26',
  kind: 'Extraordinaria',
  number: 1,
  year: 2026,
  topic: 'Ensayo',
  date_status: 'Por confirmar',
  starts_on: null,
  ends_on: null,
  revision: 1,
}

function change(label: string, value: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value } })
}

it('CP-16-01: shows the yearly calendar with unconfirmed dates, never invented', async () => {
  stubApi(on('GET', '/api/cdh-sessions?year=2026', { body: [S26] }))
  render(<SessionsView initialYear={2026} />)
  const row = await screen.findByText(/Extraordinaria 01\/2026/)
  expect(row.closest('li')?.textContent).toContain('Fechas Por confirmar')
  expect(row.closest('li')?.textContent).toContain('Ensayo')
})

it('registers a session through the API and refreshes the calendar', async () => {
  let saved = false
  const calls = stubApi(
    on('GET', '/api/cdh-sessions?year=2026', () => ({ body: saved ? [S26] : [] })),
    on('POST', '/api/cdh-sessions', () => {
      saved = true
      return { status: 201, body: S26 }
    }),
  )
  render(<SessionsView initialYear={2026} />)
  await screen.findByText('No hay sesiones registradas para 2026.')
  change('Tipo', 'Extraordinaria')
  change('Número', '1')
  change('Año de la sesión', '2026')
  change('Tema', 'Ensayo')
  change('Fechas', 'Por confirmar')
  fireEvent.click(screen.getByRole('button', { name: 'Guardar sesión' }))
  await screen.findByText(/Extraordinaria 01\/2026/)
  const post = calls.find((c) => c.method === 'POST')
  expect(post?.body).toEqual({
    kind: 'Extraordinaria',
    number: 1,
    year: 2026,
    topic: 'Ensayo',
    date_status: 'Por confirmar',
    starts_on: null,
    ends_on: null,
  })
})

it('CP-16-02: shows the rejected field and keeps the typed data', async () => {
  stubApi(
    on('GET', '/api/cdh-sessions?year=2026', { body: [] }),
    on('POST', '/api/cdh-sessions', {
      status: 422,
      body: { detail: { message: 'Datos incompletos o incompatibles', fields: { ends_on: 'El término no puede preceder al inicio' } } },
    }),
  )
  render(<SessionsView initialYear={2026} />)
  change('Número', '2')
  change('Año de la sesión', '2026')
  change('Fechas', 'Confirmadas')
  change('Inicio', '2026-10-10')
  change('Término', '2026-10-09')
  fireEvent.click(screen.getByRole('button', { name: 'Guardar sesión' }))
  await screen.findByText('El término no puede preceder al inicio')
  expect((screen.getByLabelText('Inicio') as HTMLInputElement).value).toBe('2026-10-10')
  expect((screen.getByLabelText('Número') as HTMLInputElement).value).toBe('2')
})

it('CP-16-03: reports a server denial', async () => {
  stubApi(
    on('GET', '/api/cdh-sessions?year=2026', { body: [] }),
    on('POST', '/api/cdh-sessions', { status: 403, body: { detail: { message: 'Solo Dirección y funcionarios gestionan sesiones' } } }),
  )
  render(<SessionsView initialYear={2026} />)
  fireEvent.click(screen.getByRole('button', { name: 'Guardar sesión' }))
  const denial = await screen.findByText('Solo Dirección y funcionarios gestionan sesiones')
  expect(denial.textContent).toBe('Solo Dirección y funcionarios gestionan sesiones')
  expect(screen.queryByRole('button', { name: /Editar Extraordinaria/ })).toBeNull()
})

it('maintains a session sending the expected revision', async () => {
  const calls = stubApi(
    on('GET', '/api/cdh-sessions?year=2026', { body: [S26] }),
    on('PUT', '/api/cdh-sessions/s26', { body: { ...S26, topic: 'Ensayo actualizado', revision: 2 } }),
  )
  render(<SessionsView initialYear={2026} />)
  fireEvent.click(await screen.findByRole('button', { name: 'Editar Extraordinaria 01/2026' }))
  change('Tema', 'Ensayo actualizado')
  fireEvent.click(screen.getByRole('button', { name: 'Guardar cambios' }))
  await waitFor(() => expect(calls.some((c) => c.method === 'PUT')).toBe(true))
  expect(calls.find((c) => c.method === 'PUT')?.body).toMatchObject({ topic: 'Ensayo actualizado', expected_revision: 1 })
})
