import { api } from './http'

export type CdhSession = {
  id: string
  kind: 'Ordinaria' | 'Extraordinaria'
  number: number
  year: number
  topic: string | null
  date_status: 'Confirmadas' | 'Tentativas' | 'Por confirmar'
  starts_on: string | null
  ends_on: string | null
  revision: number
}

export type SessionPayload = {
  kind: string
  number: number | null
  year: number | null
  topic: string | null
  date_status: string
  starts_on: string | null
  ends_on: string | null
}

export type ClassificationRequest = {
  id: string
  author_id: string
  name: string
  item: string
  context: string
  reference: string
  year: number | null
  session_id: string | null
  status: 'Pendiente' | 'Devuelta' | 'Rechazada' | 'Aprobada'
  revision: number
}

export type RequestPayload = {
  name: string
  item: string
  context: string
  reference: string
  year: number | null
  session_id: string | null
}

export type DecisionPayload = {
  decision: 'aprobar' | 'devolver' | 'rechazar'
  expected_revision: number
  observation: string | null
  sensitivity: string | null
  year: number | null
  session_id: string | null
}

export type DecisionResult = {
  request: ClassificationRequest
  resolution_id: string | null
  version_id: string | null
  replayed: boolean
}

export type PeriodVersion = {
  id: string
  year: number
  session_id: string
  session_label: string
  work_state: string
}

export type Resolution = {
  id: string
  name: string
  item: string
  context: string
  reference: string
  sensitivity: string
  lifecycle: string
  locked: boolean
  request_id: string | null
  versions: PeriodVersion[]
}

export type DirectPayload = RequestPayload & { sensitivity: string | null; operation_key: string }

export const sessionLabel = (s: Pick<CdhSession, 'kind' | 'number' | 'year'>) =>
  `${s.kind} ${String(s.number).padStart(2, '0')}/${s.year}`

export const listSessions = (year: number) => api<CdhSession[]>(`/api/cdh-sessions?year=${year}`)
export const createSession = (body: SessionPayload) =>
  api<CdhSession>('/api/cdh-sessions', { method: 'POST', body })
export const updateSession = (id: string, body: SessionPayload & { expected_revision: number }) =>
  api<CdhSession>(`/api/cdh-sessions/${id}`, { method: 'PUT', body })

export const listRequests = () => api<ClassificationRequest[]>('/api/classification-requests')
export const submitRequest = (body: RequestPayload & { operation_key: string }) =>
  api<ClassificationRequest>('/api/classification-requests', { method: 'POST', body })
export const correctRequest = (id: string, body: RequestPayload & { expected_revision: number }) =>
  api<ClassificationRequest>(`/api/classification-requests/${id}`, { method: 'PUT', body })
export const decideRequest = (id: string, body: DecisionPayload) =>
  api<DecisionResult>(`/api/classification-requests/${id}/decision`, { method: 'POST', body })

export const listResolutions = () => api<Resolution[]>('/api/resolutions')
export const createResolution = (body: DirectPayload) =>
  api<Resolution>('/api/resolutions', { method: 'POST', body })
export const addPeriod = (id: string, body: { year: number | null; session_id: string | null }) =>
  api<PeriodVersion>(`/api/resolutions/${id}/versions`, { method: 'POST', body })
