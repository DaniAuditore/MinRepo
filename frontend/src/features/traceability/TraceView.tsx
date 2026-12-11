import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { api, errorOf } from '../../api/http'
import { listResolutions } from '../../api/records'
import type { Resolution } from '../../api/records'
import type { Account } from '../identity/account'

type AuditEvent = {
  id: number
  actor: string | null
  action: string
  object_type: string
  object_id: string
  occurred_at: string
  reason: string | null
  changes: Record<string, unknown>
}
type EventPage = { events: AuditEvent[]; next_before: number | null }

const OBJECT_TYPES = {
  resolution: 'Resolución', resolution_version: 'Versión', classification_request: 'Solicitud',
  task: 'Tarea', cdh_session: 'Sesión CDH', account: 'Cuenta', thematic_tag: 'Etiqueta',
}

function EventList({ events }: { events: AuditEvent[] }) {
  if (!events.length) return <p>No se encontraron eventos autorizados.</p>
  return (
    <table>
      <caption>Eventos registrados</caption>
      <thead><tr>
        <th scope="col">Fecha y hora</th><th scope="col">Actor</th><th scope="col">Acción</th>
        <th scope="col">Objeto</th><th scope="col">Motivo y cambios</th>
      </tr></thead>
      <tbody>{events.map((event) => (
        <tr key={event.id}>
          <td><time dateTime={event.occurred_at}>{new Date(event.occurred_at).toLocaleString('es-CL')}</time></td>
          <td>{event.actor ?? 'Provisión local'}</td>
          <td>{event.action}</td>
          <td>{OBJECT_TYPES[event.object_type as keyof typeof OBJECT_TYPES] ?? event.object_type} · <code>{event.object_id}</code></td>
          <td>
            {event.reason && <p>{event.reason}</p>}
            {Object.keys(event.changes).length > 0 && (
              <details><summary>Ver cambios</summary><pre>{JSON.stringify(event.changes, null, 2)}</pre></details>
            )}
          </td>
        </tr>
      ))}</tbody>
    </table>
  )
}

export function TraceView({ account }: { account: Account }) {
  const director = account.role === 'Dirección'
  const [resolutions, setResolutions] = useState<Resolution[]>([])
  const [actors, setActors] = useState<Account[]>([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [page, setPage] = useState<EventPage>()
  const [url, setUrl] = useState('')

  useEffect(() => {
    let ignore = false
    void listResolutions()
      .then((records) => { if (!ignore) setResolutions(records) })
      .catch((failure: unknown) => { if (!ignore) setError(errorOf(failure).message) })
    if (director) {
      void api<Account[]>('/api/accounts')
        .then((people) => { if (!ignore) setActors(people) })
        .catch((failure: unknown) => { if (!ignore) setError(errorOf(failure).message) })
    }
    return () => { ignore = true }
  }, [director])

  async function load(path: string, before?: number) {
    setBusy(true)
    setError('')
    if (before === undefined) setPage(undefined)
    try {
      const request = before === undefined ? path : `${path}${path.includes('?') ? '&' : '?'}before=${before}`
      const result = await api<EventPage>(request)
      setPage((last) => before === undefined ? result : {
        ...result, events: [...(last?.events ?? []), ...result.events],
      })
      setUrl(path)
    } catch (failure) {
      const result = errorOf(failure)
      setPage(undefined)
      setError([result.message, ...Object.values(result.fields)].join(' · '))
    } finally {
      setBusy(false)
    }
  }

  function globalQuery(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const params = new URLSearchParams()
    for (const [key, input] of new FormData(event.currentTarget)) {
      const value = String(input).trim()
      if (value) params.set(key, key === 'from' || key === 'to' ? new Date(value).toISOString() : value)
    }
    void load(`/api/audit?${params}`)
  }

  function historyQuery(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const subject = new FormData(event.currentTarget).get('subject')
    if (subject) void load(`/api/history/${subject}`)
  }

  return (
    <>
      <h1>Trazabilidad</h1>
      <h2>Historial de un objeto</h2>
      <form onSubmit={historyQuery}>
        <fieldset disabled={busy}>
          <label>Resolución o versión <select name="subject" required defaultValue="">
            <option value="">Seleccione un objeto autorizado</option>
            {resolutions.map((resolution) => (
              <optgroup key={resolution.id} label={resolution.name}>
                <option value={`resolution/${resolution.id}`}>{resolution.name}</option>
                {resolution.versions.map((version) => <option key={version.id} value={`resolution_version/${version.id}`}>
                  {resolution.name} · {version.session_label}
                </option>)}
              </optgroup>
            ))}
          </select></label>
          <button type="submit">Consultar historial</button>
        </fieldset>
      </form>
      {director && <>
        <h2>Auditoría global</h2>
        <form onSubmit={globalQuery}>
          <fieldset disabled={busy}>
            <label>Actor <select name="actor_id" defaultValue="">
              <option value="">Todos</option>
              {actors.map((person) => <option key={person.id} value={person.id}>{person.identifier}</option>)}
            </select></label>
            <label>Tipo de objeto <select name="object_type" defaultValue="">
              <option value="">Todos</option>
              {Object.entries(OBJECT_TYPES).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
            </select></label>
            <label>ID del objeto <input name="object_id" /></label>
            <label>Desde <input name="from" type="datetime-local" /></label>
            <label>Hasta <input name="to" type="datetime-local" /></label>
            <button type="submit">Consultar auditoría</button>
          </fieldset>
        </form>
      </>}
      {error && <p role="alert">{error}</p>}
      {page && <EventList events={page.events} />}
      {page?.next_before != null && (
        <button type="button" disabled={busy} onClick={() => void load(url, page.next_before ?? undefined)}>Cargar más eventos</button>
      )}
    </>
  )
}
