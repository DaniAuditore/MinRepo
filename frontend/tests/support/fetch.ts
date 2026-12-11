import { vi } from 'vitest'

export type Call = { method: string; url: string; body: unknown; headers: Headers }
type Reply = { status?: number; body?: unknown }
type Route = (call: Call) => Reply | undefined

/** Stub the network boundary only; every rule still comes from the server reply. */
export function stubApi(...routes: Route[]) {
  const calls: Call[] = []
  const http = vi.fn<typeof fetch>(async (input, init) => {
    const call: Call = {
      method: init?.method ?? 'GET',
      url: String(input),
      body: init?.body ? JSON.parse(String(init.body)) : undefined,
      headers: new Headers(init?.headers),
    }
    calls.push(call)
    for (const route of routes) {
      const reply = route(call)
      if (reply) {
        if (reply.status === 204) return new Response(null, { status: 204 })
        return Response.json(reply.body ?? null, { status: reply.status ?? 200 })
      }
    }
    return Response.json({ detail: 'Not Found' }, { status: 404 })
  })
  vi.stubGlobal('fetch', http)
  return calls
}

export const on =
  (method: string, url: string | RegExp, reply: Reply | ((call: Call) => Reply)): Route =>
  (call) => {
    const matches = typeof url === 'string' ? call.url === url : url.test(call.url)
    if (call.method !== method || !matches) return undefined
    return typeof reply === 'function' ? reply(call) : reply
  }
