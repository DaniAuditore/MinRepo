import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { afterEach, expect, it } from 'vitest'
import { ResolutionsView } from '../src/features/records/ResolutionsView'
import { on, stubApi } from './support/fetch'

afterEach(cleanup)

const RB = {
  id: 'rb', name: 'Ensayo Agua', item: 'III', context: 'Seguimiento', reference: 'SIM/REF/2',
  sensitivity: 'baja', lifecycle: 'Activa', locked: false, request_id: null,
  versions: [{ id: 'v25', year: 2025, session_id: 's25', session_label: 'Ordinaria 01/2025', work_state: 'Editable' }],
}
const S24 = {
  id: 's24', kind: 'Ordinaria', number: 1, year: 2024, topic: null,
  date_status: 'Confirmadas', starts_on: '2024-04-01', ends_on: '2024-04-05', revision: 1,
}
const S25 = { ...S24, id: 's25', year: 2025, starts_on: '2025-04-01', ends_on: '2025-04-05' }

function change(scope: HTMLElement, label: string, value: string) {
  fireEvent.change(within(scope).getByLabelText(label), { target: { value } })
}

it('lists authorized resolutions with their period versions', async () => {
  stubApi(on('GET', '/api/resolutions', { body: [RB] }))
  render(<ResolutionsView />)
  const item = (await screen.findByText('Ensayo Agua')).closest('li') as HTMLElement
  expect(item.textContent).toContain('sensibilidad baja')
  expect(item.textContent).toContain('2025 · Ordinaria 01/2025 · Editable')
})

it('CP-06-01: Dirección creates a resolution directly with an operation key', async () => {
  let created = false
  const calls = stubApi(
    on('GET', '/api/resolutions', () => ({ body: created ? [RB] : [] })),
    on('GET', '/api/cdh-sessions?year=2025', { body: [S25] }),
    on('POST', '/api/resolutions', () => {
      created = true
      return { status: 201, body: RB }
    }),
  )
  render(<ResolutionsView />)
  const form = screen.getByRole('form', { name: 'Alta directa' })
  change(form, 'Nombre', 'Ensayo Agua')
  change(form, 'Ítem', 'III')
  change(form, 'Contexto', 'Seguimiento')
  change(form, 'Referencia', 'SIM/REF/2')
  change(form, 'Sensibilidad', 'baja')
  change(form, 'Año del período', '2025')
  await within(form).findByRole('option', { name: 'Ordinaria 01/2025' })
  change(form, 'Sesión del período', 's25')
  fireEvent.click(within(form).getByRole('button', { name: 'Crear resolución' }))
  await screen.findByText('Ensayo Agua')
  const post = calls.find((c) => c.method === 'POST')
  expect(post?.body).toMatchObject({
    name: 'Ensayo Agua', item: 'III', sensitivity: 'baja', year: 2025, session_id: 's25',
  })
  expect((post?.body as { operation_key: string }).operation_key).toMatch(/^[0-9a-f-]{36}$/)
})

it('CP-06-02: shows a missing classification without leaving a record', async () => {
  stubApi(
    on('GET', '/api/resolutions', { body: [] }),
    on('POST', '/api/resolutions', {
      status: 422, body: { detail: { message: 'Datos incompletos o incompatibles', fields: { sensitivity: 'Fije la sensibilidad baja, media o alta' } } },
    }),
  )
  render(<ResolutionsView />)
  fireEvent.click(screen.getByRole('button', { name: 'Crear resolución' }))
  const requirement = await screen.findByText('Fije la sensibilidad baja, media o alta')
  expect(requirement.textContent).toBe('Fije la sensibilidad baja, media o alta')
  expect(screen.queryByRole('button', { name: /Agregar período a/ })).toBeNull()
})

it('CP-07-01: adds a period version to a resolution', async () => {
  const calls = stubApi(
    on('GET', '/api/resolutions', { body: [RB] }),
    on('GET', '/api/cdh-sessions?year=2024', { body: [S24] }),
    on('POST', '/api/resolutions/rb/versions', {
      status: 201, body: { id: 'v24', year: 2024, session_id: 's24', session_label: 'Ordinaria 01/2024', work_state: 'Editable' },
    }),
  )
  render(<ResolutionsView />)
  fireEvent.click(await screen.findByRole('button', { name: 'Agregar período a Ensayo Agua' }))
  const form = screen.getByRole('form', { name: 'Nuevo período de Ensayo Agua' })
  change(form, 'Año del período', '2024')
  await within(form).findByRole('option', { name: 'Ordinaria 01/2024' })
  change(form, 'Sesión del período', 's24')
  fireEvent.click(within(form).getByRole('button', { name: 'Agregar versión' }))
  await waitFor(() => expect(calls.some((c) => c.url === '/api/resolutions/rb/versions')).toBe(true))
  expect(calls.find((c) => c.url === '/api/resolutions/rb/versions')?.body).toEqual({ year: 2024, session_id: 's24' })
})

it('CP-07-02: reports a duplicated period from the server', async () => {
  stubApi(
    on('GET', '/api/resolutions', { body: [RB] }),
    on('GET', '/api/cdh-sessions?year=2025', { body: [S25] }),
    on('POST', '/api/resolutions/rb/versions', {
      status: 409, body: { detail: { message: 'Ya existe una versión para esa resolución, año y sesión' } },
    }),
  )
  render(<ResolutionsView />)
  fireEvent.click(await screen.findByRole('button', { name: 'Agregar período a Ensayo Agua' }))
  const form = screen.getByRole('form', { name: 'Nuevo período de Ensayo Agua' })
  change(form, 'Año del período', '2025')
  await within(form).findByRole('option', { name: 'Ordinaria 01/2025' })
  change(form, 'Sesión del período', 's25')
  fireEvent.click(within(form).getByRole('button', { name: 'Agregar versión' }))
  const conflict = await screen.findByText('Ya existe una versión para esa resolución, año y sesión')
  expect(conflict.textContent).toContain('Ya existe una versión')
  expect(screen.getByRole('form', { name: 'Nuevo período de Ensayo Agua' })).toBeTruthy()
})
