type Health = { status: 'ok' }

function isHealthy(body: unknown): body is Health {
  return typeof body === 'object' && body !== null && 'status' in body && body.status === 'ok'
}

export async function getHealth(signal: AbortSignal): Promise<Health> {
  const response = await fetch('/api/health', { signal, cache: 'no-store' })
  if (response.status !== 200) throw new Error('Health request failed')

  const body: unknown = await response.json()
  if (!isHealthy(body)) throw new Error('Unexpected health response')
  return body
}
