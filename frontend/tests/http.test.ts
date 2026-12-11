import { afterEach, expect, it } from 'vitest'
import { ApiError, api } from '../src/api/http'
import { on, stubApi } from './support/fetch'

afterEach(() => undefined)

it('sends JSON mutations with the application header and no client role', async () => {
  const calls = stubApi(on('POST', '/api/x', { status: 201, body: { ok: true } }))
  await expect(api('/api/x', { method: 'POST', body: { a: 1 } })).resolves.toEqual({ ok: true })
  expect(calls[0].body).toEqual({ a: 1 })
  expect(calls[0].headers.get('Content-Type')).toBe('application/json')
  expect(calls[0].headers.get('X-PSMR-Request')).toBe('1')
  expect(calls[0].headers.has('X-Role')).toBe(false)
})

it('turns validation failures into field messages', async () => {
  stubApi(
    on('POST', '/api/x', {
      status: 422,
      body: { detail: { message: 'Datos incompletos', fields: { reference: 'Indique la referencia' } } },
    }),
  )
  const error = await api('/api/x', { method: 'POST', body: {} }).catch((e: unknown) => e)
  expect(error).toBeInstanceOf(ApiError)
  expect((error as ApiError).status).toBe(422)
  expect((error as ApiError).fields).toEqual({ reference: 'Indique la referencia' })
  expect((error as ApiError).message).toBe('Datos incompletos')
})

it.each([
  [401, 'Inicie sesión para continuar'],
  [403, 'Operación no permitida para la cuenta actual'],
  [500, 'No se pudo confirmar la operación; consulte antes de reintentar'],
])('explains status %i without inventing success', async (status, message) => {
  stubApi(on('GET', '/api/x', { status, body: { detail: 'opaque' } }))
  const error = (await api('/api/x').catch((e: unknown) => e)) as ApiError
  expect(error.status).toBe(status)
  expect(error.message).toBe(message)
})
