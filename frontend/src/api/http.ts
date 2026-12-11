/** Same-origin JSON client. Authorization is decided by the server, never here. */
export class ApiError extends Error {
  constructor(
    readonly status: number,
    message: string,
    readonly fields: Record<string, string> = {},
  ) {
    super(message)
  }
}

const UNCERTAIN = 'No se pudo confirmar la operación; consulte antes de reintentar'
const FALLBACK: Record<number, string> = {
  401: 'Inicie sesión para continuar',
  403: 'Operación no permitida para la cuenta actual',
  404: 'Recurso no encontrado',
  409: 'La operación entra en conflicto con el estado actual',
  422: 'Datos incompletos o incompatibles',
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

function failure(status: number, payload: unknown): ApiError {
  const detail = isRecord(payload) && isRecord(payload.detail) ? payload.detail : undefined
  const message =
    detail && typeof detail.message === 'string' ? detail.message : (FALLBACK[status] ?? UNCERTAIN)
  const fields: Record<string, string> = {}
  if (detail && isRecord(detail.fields)) {
    for (const [name, text] of Object.entries(detail.fields)) {
      if (typeof text === 'string') fields[name] = text
    }
  }
  return new ApiError(status, message, fields)
}

export async function api<T>(
  path: string, init: { method?: string; body?: unknown; operationKey?: string } = {},
): Promise<T> {
  const method = init.method ?? 'GET'
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (method !== 'GET') {
    headers['Content-Type'] = 'application/json'
    // Non-simple header required for browser mutations (ADR 007).
    headers['X-PSMR-Request'] = '1'
    if (init.operationKey) headers['Idempotency-Key'] = init.operationKey
  }
  let response: Response
  try {
    response = await fetch(path, {
      method,
      headers,
      credentials: 'same-origin',
      cache: 'no-store',
      body: init.body === undefined ? undefined : JSON.stringify(init.body),
    })
  } catch {
    throw new ApiError(0, UNCERTAIN)
  }
  const payload: unknown = await response.json().catch(() => null)
  if (!response.ok) throw failure(response.status, payload)
  return payload as T
}

export function errorOf(error: unknown): ApiError {
  return error instanceof ApiError ? error : new ApiError(0, UNCERTAIN)
}
