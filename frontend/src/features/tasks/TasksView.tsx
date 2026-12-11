import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { api, errorOf } from '../../api/http'
import type { Account } from '../identity/account'
import { TagCatalog, VersionEditor } from '../records/VersionEditor'
import { AssignmentForm } from './AssignmentForm'

export type Task = {
  id: string
  title: string
  description: string
  priority: string
  state: 'En curso' | 'Pendiente de revisión' | 'Suspendida' | 'Completada'
  assignee_id: string
  supervisor_id: string | null
  assigned_by: string
  due_date: string | null
  version_id: string | null
}

type Detail = { task: Task; history: {
  actor: string; occurred_at: string; reason: string | null; action: string
}[] }

const ACTIONS: Record<string, string> = {
  'task.assign': 'Asignación',
  'task.progress': 'Avance',
  'task.suspend': 'Suspensión',
  'task.finish': 'Término reportado',
  'task.return': 'Devolución',
  'task.close': 'Cierre',
}

export function TasksView({ account }: { account: Account }) {
  const [tasks, setTasks] = useState<Task[]>([])
  const [detail, setDetail] = useState<Detail>()
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [editVersion, setEditVersion] = useState<string | null>(null)
  const progressKeys = useRef(new Map<string, string>())

  useEffect(() => {
    let ignore = false
    void api<Task[]>('/api/tasks')
      .then((results) => { if (!ignore) setTasks(results) })
      .catch((failure: unknown) => { if (!ignore) setError(errorOf(failure).message) })
    return () => { ignore = true }
  }, [])

  async function open(id: string) {
    setBusy(true)
    setError('')
    setNotice('')
    setDetail(undefined)
    setEditVersion(null)
    try {
      setDetail(await api<Detail>(`/api/tasks/${id}`))
    } catch (failure) {
      setError(errorOf(failure).message)
    } finally {
      setBusy(false)
    }
  }

  const task = detail?.task
  const own = task?.assignee_id === account.id
  const staff = account.role === 'Funcionario' || account.role === 'Dirección'
  const canReview = task && (
    (own && staff && task.state === 'En curso') ||
    (account.role === 'Funcionario' && task.supervisor_id === account.id && task.state === 'Pendiente de revisión')
  )

  async function submitAction(
    event: FormEvent<HTMLFormElement>, task: Task, action: 'progress' | 'finish' | 'approve' | 'return',
  ) {
    event.preventDefault()
    const form = event.currentTarget
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const body = Object.fromEntries(new FormData(form))
      const review = action === 'approve' || action === 'return'
      const progress = action === 'progress' ? JSON.stringify([task.id, String(body.note).trim()]) : null
      let operationKey: string | undefined
      if (progress !== null) {
        operationKey = progressKeys.current.get(progress) ?? crypto.randomUUID()
        progressKeys.current.set(progress, operationKey)
      }
      const updated = await api<Task>(`/api/tasks/${task.id}/${review ? 'review' : action}`, {
        method: 'POST', body: review ? { ...body, decision: action } : body, operationKey,
      })
      if (!updated) throw errorOf(null)
      if (progress !== null) progressKeys.current.delete(progress)
      form.reset()
      setNotice({
        progress: 'Avance registrado.',
        finish: 'Trabajo enviado a revisión.',
        approve: 'Tarea completada.',
        return: 'Tarea devuelta.',
      }[action])
      if (updated.state !== 'En curso') setEditVersion(null)
      setTasks((current) => current.map((entry) => entry.id === updated.id ? updated : entry))
      setDetail((current) => current && { ...current, task: updated })
      const result = await api<Detail>(`/api/tasks/${task.id}`)
      setDetail({ ...result, task: updated })
    } catch (failure) {
      setError(errorOf(failure).message)
    } finally {
      setBusy(false)
    }
  }

  function assigned(task: Task) {
    setTasks((current) => [task, ...current.filter((entry) => entry.id !== task.id)])
    setNotice('Tarea asignada.')
  }

  return (
    <>
      <h1>Tareas</h1>
      {(account.role === 'Funcionario' || account.role === 'Dirección') && (
        <AssignmentForm account={account} onAssigned={assigned} />
      )}
      {account.role === 'Dirección' && <TagCatalog />}
      {error && <p role="alert">{error}</p>}
      {notice && <p role="status">{notice}</p>}
      <ul aria-label="Tareas autorizadas">
        {tasks.map((task) => <li key={task.id}>
          <button disabled={busy} onClick={() => void open(task.id)}>{task.title}</button> · {task.state}
        </li>)}
      </ul>
      {detail && (
        <section aria-label="Detalle de tarea">
          <h2>{detail.task.title}</h2>
          <p>{detail.task.description}</p>
          <p>{detail.task.state} · Prioridad {detail.task.priority}{detail.task.due_date && ` · Vence ${detail.task.due_date}`}</p>
          <h3>Historial</h3>
          <ol>
            {detail.history.map((event, index) => <li key={`${event.occurred_at}:${index}`}>
              {ACTIONS[event.action] ?? event.action} · {event.actor} ·{' '}
              <time dateTime={event.occurred_at}>{new Date(event.occurred_at).toLocaleString('es-CL')}</time>
              {event.reason && ` · ${event.reason}`}
            </li>)}
          </ol>
          {detail.task.assignee_id === account.id && detail.task.state === 'En curso' && (
            <form onSubmit={(event) => void submitAction(event, detail.task, 'progress')}>
              <fieldset disabled={busy}>
                <label>Avance <textarea name="note" required maxLength={4000} /></label>
                <button type="submit">Registrar avance</button>
              </fieldset>
            </form>
          )}
          {detail.task.assignee_id === account.id && detail.task.state === 'En curso' && detail.task.version_id && (
            <button onClick={() => setEditVersion(detail.task.version_id)}>Editar versión asignada</button>
          )}
          {editVersion && <VersionEditor key={editVersion} versionId={editVersion} />}
          {own && !staff && detail.task.state === 'En curso' && (
            <form onSubmit={(event) => void submitAction(event, detail.task, 'finish')}>
              <fieldset disabled={busy}>
                <label>Nota de término (opcional) <textarea name="note" maxLength={4000} /></label>
                <button type="submit">Reportar término</button>
              </fieldset>
            </form>
          )}
          {canReview && <>
            <form onSubmit={(event) => void submitAction(event, detail.task, 'approve')}>
              <button disabled={busy} type="submit">Aprobar cierre</button>
            </form>
            {detail.task.state === 'Pendiente de revisión' && (
              <form onSubmit={(event) => void submitAction(event, detail.task, 'return')}>
                <fieldset disabled={busy}>
                  <label>Observación de devolución <textarea name="note" required maxLength={4000} /></label>
                  <button type="submit">Devolver a En curso</button>
                </fieldset>
              </form>
            )}
          </>}
        </section>
      )}
    </>
  )
}
