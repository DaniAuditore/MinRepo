import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { App } from '../src/app/App'

const director = { id: 'director', identifier: 'D1', role: 'Dirección', active: true }
const staff = { id: 'staff', identifier: 'F1', role: 'Funcionario', active: true }

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

it('signs in with a same-origin mutation and clears the displayed session after logout', async () => {
  const fetcher = vi.fn(async (url: string) => {
    if (url === '/api/health') return Response.json({ status: 'ok' })
    if (url === '/api/auth/login') return Response.json(staff)
    if (url === '/api/auth/logout') return new Response(null, { status: 204 })
    return new Response(null, { status: 401 })
  })
  vi.stubGlobal('fetch', fetcher)
  render(<App />)
  await waitFor(() => expect(screen.getByLabelText('Identificador').closest('fieldset')?.disabled).toBe(false))
  fireEvent.change(await screen.findByLabelText('Identificador'), { target: { value: 'F1' } })
  fireEvent.change(screen.getByLabelText('Contraseña'), { target: { value: 'synthetic-only' } })
  fireEvent.click(screen.getByRole('button', { name: 'Iniciar sesión' }))
  const logout = await screen.findByRole('button', { name: 'Cerrar sesión' })
  expect(screen.getByText('F1 · Funcionario')).toBeTruthy()
  expect(screen.queryByRole('heading', { name: 'Administrar cuentas' })).toBeNull()
  expect(fetcher).toHaveBeenCalledWith('/api/auth/login', expect.objectContaining({
    method: 'POST', credentials: 'same-origin',
    headers: expect.objectContaining({ 'X-PSMR-Request': '1' }),
  }))
  fireEvent.click(logout)
  await screen.findByRole('button', { name: 'Iniciar sesión' })
  expect(screen.queryByText('F1 · Funcionario')).toBeNull()
})

it('loads the accounts of a current director, creates an account and deactivates it', async () => {
  let accounts = [director]
  const fetcher = vi.fn(async (url: string, init?: RequestInit) => {
    if (url === '/api/health') return Response.json({ status: 'ok' })
    if (url === '/api/auth/me') return Response.json(director)
    if (url === '/api/accounts' && init?.method === 'POST') {
      accounts = [...accounts, staff]
      return Response.json(staff, { status: 201 })
    }
    if (url === '/api/accounts/staff/deactivate') {
      const inactive = { ...staff, active: false }
      accounts = [director, inactive]
      return Response.json(inactive)
    }
    return Response.json(accounts)
  })
  vi.stubGlobal('fetch', fetcher)
  vi.stubGlobal('confirm', () => true)
  render(<App />)
  await screen.findByRole('heading', { name: 'Administrar cuentas' })
  await screen.findByRole('button', { name: 'Desactivar D1' })
  fireEvent.change(screen.getByLabelText('Identificador'), { target: { value: 'F1' } })
  fireEvent.change(screen.getByLabelText('Contraseña inicial'), { target: { value: 'synthetic-only' } })
  fireEvent.click(screen.getByRole('button', { name: 'Crear cuenta' }))
  fireEvent.click(await screen.findByRole('button', { name: 'Desactivar F1' }))
  await waitFor(() => expect(screen.queryByRole('button', { name: 'Desactivar F1' })).toBeNull())
  expect(screen.getByText('Inactiva')).toBeTruthy()
})
