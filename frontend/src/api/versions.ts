import { api } from './http'

export type Tag = { id: string; name: string }

export type Ficha = {
  estado?: string | null
  resumen?: string | null
  periodicidad?: string | null
  chile_core_group?: boolean | null
  composicion_core_group?: string | null
  copatrocinio?: boolean | null
  nomenclatura_adoptada?: string | null
  borrador?: string | null
  adopcion?: string | null
  voto?: string | null
  voto_motivo?: string | null
  dialogo?: string | null
}

export type VersionDetail = {
  id: string
  resolution_id: string
  resolution_name: string
  item: string
  year: number
  session_label: string
  work_state: 'Editable' | 'Pendiente de Validación' | 'Certificada'
  revision: number
  content: Ficha
  tags: Tag[]
  author_identifier: string
  saved_at: string
  history: { number: number; author_identifier: string; created_at: string }[]
  editable_by_me: boolean
}

export type RevisionDetail = {
  number: number
  content: Ficha
  tags: Tag[]
  author_identifier: string
  created_at: string
}

export type SavePayload = {
  operation_key: string
  expected_revision: number
  content: Ficha
  tag_ids: string[]
}

export const getVersion = (id: string) => api<VersionDetail>(`/api/versions/${id}`)
export const getRevision = (id: string, number: number) =>
  api<RevisionDetail>(`/api/versions/${id}/revisions/${number}`)
export const saveContent = (id: string, body: SavePayload) =>
  api<VersionDetail>(`/api/versions/${id}/content`, { method: 'PUT', body })
export const listTags = () => api<Tag[]>('/api/tags')
export const createTag = (name: string | null) => api<Tag>('/api/tags', { method: 'POST', body: { name } })
