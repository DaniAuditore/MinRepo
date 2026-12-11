import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { api, errorOf } from '../../api/http'
import { listResolutions, listSessions, sessionLabel } from '../../api/records'
import type { CdhSession, Resolution } from '../../api/records'
import type { Account } from '../identity/account'
import type { Task } from './TasksView'

type Candidate = Pick<Account, 'id' | 'identifier' | 'role'>

export function AssignmentForm({ account, onAssigned }: { account: Account; onAssigned: (task: Task) => void }) {
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [records, setRecords] = useState<Resolution[]>([])
  const [sessions, setSessions] = useState<CdhSession[]>([])
  const [kind, setKind] = useState('version_id')
  const [year, setYear] = useState(new Date().getFullYear())
  const [busy, setBusy] = useState(true)
  const [error, setError] = useState('')
  const key = useRef<string | null>(null)

  useEffect(() => {
    let ignore = false
    void Promise.all([api<Candidate[]>('/api/tasks/assignees'), listResolutions()])
      .then(([people, resolutions]) => {
        if (!ignore) { setCandidates(people); setRecords(resolutions) }
      })
      .catch((failure: unknown) => { if (!ignore) setError(errorOf(failure).message) })
      .finally(() => { if (!ignore) setBusy(false) })
    return () => { ignore = true }
  }, [])

  useEffect(() => {
    if (kind !== 'session_id' || year < 1900 || year > 2100) return
    let ignore = false
    void listSessions(year)
      .then((loaded) => { if (!ignore) setSessions(loaded) })
      .catch((failure: unknown) => { if (!ignore) setError(errorOf(failure).message) })
    return () => { ignore = true }
  }, [kind, year])

  const options = kind === 'version_id'
    ? records.flatMap((record) => record.versions.map((version) => ({
      id: version.id, label: `${record.name} · ${version.session_label}`,
    })))
    : kind === 'resolution_id'
      ? records.map((record) => ({ id: record.id, label: record.name }))
      : sessions.filter((session) => session.year === year).map((session) => ({
        id: session.id, label: sessionLabel(session),
      }))

  async function assign(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const { target, due_date, supervisor_id, ...fields } = Object.fromEntries(new FormData(form))
    key.current ??= crypto.randomUUID()
    setBusy(true)
    setError('')
    try {
      const task = await api<Task>('/api/tasks', { method: 'POST', body: {
        ...fields, [kind]: target, due_date: due_date || null, supervisor_id: supervisor_id || null,
        operation_key: key.current,
      } })
      onAssigned(task)
      form.reset()
      setKind('version_id')
      key.current = null
    } catch (failure) {
      const result = errorOf(failure)
      setError([result.message, ...Object.values(result.fields)].join(' · '))
    } finally {
      setBusy(false)
    }
  }

  return (
    <form onSubmit={(event) => void assign(event)} onChange={() => { key.current = null }}>
      <fieldset disabled={busy}>
        <legend>Asignar tarea</legend>
        <label>Título <input name="title" required maxLength={180} /></label>
        <label>Descripción <textarea name="description" required maxLength={4000} /></label>
        <label>Prioridad <select name="priority" defaultValue="media">
          <option value="baja">Baja</option><option value="media">Media</option><option value="alta">Alta</option>
        </select></label>
        <label>Responsable <select name="assignee_id" required defaultValue="">
          <option value="">Seleccione una cuenta</option>
          {candidates.map((person) => <option key={person.id} value={person.id}>{person.identifier} · {person.role}</option>)}
        </select></label>
        {account.role === 'Dirección' && <label>Funcionario supervisor (practicantes)
          <select name="supervisor_id" defaultValue="">
            <option value="">Seleccione si asigna a un practicante</option>
            {candidates.filter((person) => person.role === 'Funcionario').map((person) => (
              <option key={person.id} value={person.id}>{person.identifier}</option>
            ))}
          </select>
        </label>}
        <label>Tipo de objeto <select value={kind} onChange={(event) => setKind(event.target.value)}>
          <option value="version_id">Versión</option><option value="resolution_id">Resolución</option><option value="session_id">Sesión</option>
        </select></label>
        {kind === 'session_id' && <label>Año de sesión
          <input type="number" min={1900} max={2100} value={year} onChange={(event) => setYear(Number(event.target.value))} />
        </label>}
        <label>Objeto <select key={`${kind}:${year}`} name="target" required defaultValue="">
          <option value="">Seleccione un objeto</option>
          {options.map((option) => <option key={option.id} value={option.id}>{option.label}</option>)}
        </select></label>
        <label>Fecha límite (opcional) <input name="due_date" type="date" /></label>
        <button type="submit">Asignar tarea</button>
      </fieldset>
      {error && <p role="alert">{error}</p>}
    </form>
  )
}
