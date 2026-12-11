import { api } from './http'

export type TaskStatus = 'En curso' | 'Pendiente de revisión' | 'Completada' | 'Suspendida'

export type Task = {
  id: string
  title: string
  description: string
  priority: 'alta' | 'media' | 'baja'
  due_date: string | null
  assignee_id: string
  assignee_role: string
  assignee_identifier: string
  object_type: 'version' | 'resolution' | 'session'
  object_id: string
  status: TaskStatus
  revision: number
  created_by: string
}

export type TaskDetail = Task & {
  assignments: { assignee_id: string; assigned_by: string; assigned_at: string }[]
  status_changes: {
    from_status: TaskStatus | null
    to_status: TaskStatus
    actor_id: string
    observation: string | null
    changed_at: string
  }[]
  progress: { note: string; author_id: string; created_at: string }[]
}

export type Candidate = { id: string; identifier: string; role: string }

export type TaskPayload = {
  operation_key: string
  title: string | null
  description: string | null
  priority: string | null
  assignee_id: string | null
  object_type: string | null
  object_id: string | null
  due_date: string | null
}

export const listTasks = () => api<Task[]>('/api/tasks')
export const getTask = (id: string) => api<TaskDetail>(`/api/tasks/${id}`)
export const listCandidates = () => api<Candidate[]>('/api/tasks/candidates')
export const createTask = (body: TaskPayload) => api<Task>('/api/tasks', { method: 'POST', body })
export const reportProgress = (id: string, expected_revision: number, note: string | null) =>
  api<Task>(`/api/tasks/${id}/progress`, { method: 'POST', body: { expected_revision, note } })
export const reportCompletion = (id: string, expected_revision: number) =>
  api<Task>(`/api/tasks/${id}/completion-report`, { method: 'POST', body: { expected_revision } })
export const reviewTask = (
  id: string,
  expected_revision: number,
  decision: 'aprobar' | 'devolver',
  observation: string | null,
) =>
  api<Task>(`/api/tasks/${id}/review`, {
    method: 'POST',
    body: { expected_revision, decision, observation },
  })
export const closeOwnTask = (id: string, expected_revision: number) =>
  api<Task>(`/api/tasks/${id}/close`, { method: 'POST', body: { expected_revision } })
