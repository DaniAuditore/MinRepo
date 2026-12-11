import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it } from 'vitest'
import { App } from '../src/app/App'
import { on, stubApi } from './support/fetch'

afterEach(cleanup)

it('navigates between service status, sessions, requests and resolutions', async () => {
  const calls = stubApi(
    on('GET', '/api/health', { body: { status: 'ok' } }),
    on('GET', '/api/auth/me', {
      body: { id: 'staff', identifier: 'F1', role: 'Funcionario', active: true },
    }),
    on('GET', /^\/api\/cdh-sessions\?year=\d{4}$/, { body: [] }),
    on('GET', '/api/classification-requests', { body: [] }),
    on('GET', '/api/resolutions', { body: [] }),
  )
  render(<App />)
  const nav = await screen.findByRole('navigation', { name: 'Secciones' })
  expect(nav.querySelector('[aria-current="page"]')?.textContent).toBe('Estado')

  fireEvent.click(screen.getByRole('button', { name: 'Sesiones' }))
  expect(await screen.findByRole('heading', { level: 1, name: 'Sesiones del CDH' })).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Solicitudes' }))
  expect(await screen.findByRole('heading', { level: 1, name: 'Solicitudes de clasificación' })).toBeTruthy()
  fireEvent.click(screen.getByRole('button', { name: 'Resoluciones' }))
  expect(await screen.findByRole('heading', { level: 1, name: 'Resoluciones y períodos' })).toBeTruthy()
  expect(calls.some((c) => c.url === '/api/resolutions')).toBe(true)
})
