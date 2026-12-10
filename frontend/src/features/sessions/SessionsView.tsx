import { useCallback, useEffect, useState, type FormEvent } from 'react'
import {
  createSession,
  listSessions,
  sessionLabel,
  updateSession,
  type CdhSession,
  type SessionPayload,
} from '../../api/records'
import { Alert, Field, feedbackOf, toNumber, toText, type Feedback } from '../shared/forms'

type Form = {
  kind: string
  number: string
  year: string
  topic: string
  date_status: string
  starts_on: string
  ends_on: string
}

const blank = (year: number): Form => ({
  kind: 'Ordinaria',
  number: '',
  year: String(year),
  topic: '',
  date_status: 'Por confirmar',
  starts_on: '',
  ends_on: '',
})

function describeDates(session: CdhSession) {
  if (session.date_status === 'Por confirmar') return 'Fechas Por confirmar'
  const kind = session.date_status === 'Confirmadas' ? 'confirmadas' : 'tentativas'
  return `Fechas ${kind}: ${session.starts_on} al ${session.ends_on}`
}

function payloadOf(form: Form): SessionPayload {
  const dated = form.date_status !== 'Por confirmar'
  return {
    kind: form.kind,
    number: toNumber(form.number),
    year: toNumber(form.year),
    topic: toText(form.topic),
    date_status: form.date_status,
    starts_on: dated ? toText(form.starts_on) : null,
    ends_on: dated ? toText(form.ends_on) : null,
  }
}

export function SessionsView({ initialYear = new Date().getFullYear() }: { initialYear?: number }) {
  const [year, setYear] = useState(initialYear)
  const [sessions, setSessions] = useState<CdhSession[] | null>(null)
  const [form, setForm] = useState<Form>(() => blank(initialYear))
  const [editing, setEditing] = useState<CdhSession | null>(null)
  const [feedback, setFeedback] = useState<Feedback>(null)
  const [notice, setNotice] = useState('')

  const load = useCallback(async (target: number) => {
    try {
      setSessions(await listSessions(target))
    } catch (error) {
      setSessions([])
      setFeedback(feedbackOf(error))
    }
  }, [])

  useEffect(() => {
    void load(year)
  }, [load, year])

  const set = (name: keyof Form) => (value: string) => setForm((current) => ({ ...current, [name]: value }))

  function edit(session: CdhSession) {
    setEditing(session)
    setFeedback(null)
    setNotice('')
    setForm({
      kind: session.kind,
      number: String(session.number),
      year: String(session.year),
      topic: session.topic ?? '',
      date_status: session.date_status,
      starts_on: session.starts_on ?? '',
      ends_on: session.ends_on ?? '',
    })
  }

  function reset() {
    setEditing(null)
    setForm(blank(year))
  }

  async function save(event: FormEvent) {
    event.preventDefault()
    setFeedback(null)
    setNotice('')
    try {
      const body = payloadOf(form)
      const saved = editing
        ? await updateSession(editing.id, { ...body, expected_revision: editing.revision })
        : await createSession(body)
      setNotice(saved.revision > 1 ? "Cambios de la sesión guardados." : "Sesión registrada en el calendario.")
      reset()
      await load(year)
    } catch (error) {
      setFeedback(feedbackOf(error))
    }
  }

  const errors = feedback?.fields ?? {}
  return (
    <section aria-labelledby="sessions-heading">
      <h1 id="sessions-heading">Sesiones del CDH</h1>
      <Field label="Año del calendario">
        {(id) => (
          <input
            id={id}
            type="number"
            value={year}
            onChange={(e) => e.target.value.length === 4 && setYear(Number(e.target.value))}
          />
        )}
      </Field>
      {sessions === null ? (
        <p>Cargando calendario…</p>
      ) : sessions.length === 0 ? (
        <p>No hay sesiones registradas para {year}.</p>
      ) : (
        <ul className="records">
          {sessions.map((session) => (
            <li key={session.id}>
              <strong>{sessionLabel(session)}</strong>
              {session.topic && <> · {session.topic}</>} · {describeDates(session)}
              <button
                type="button"
                aria-label={`Editar ${sessionLabel(session)}`}
                onClick={() => edit(session)}
              >
                Editar
              </button>
            </li>
          ))}
        </ul>
      )}

      <form onSubmit={(e) => void save(e)} aria-label={editing ? 'Editar sesión' : 'Registrar sesión'}>
        <h2>{editing ? `Editar ${sessionLabel(editing)}` : 'Registrar sesión'}</h2>
        <Field label="Tipo" error={errors.kind}>
          {(id) => (
            <select id={id} value={form.kind} onChange={(e) => set('kind')(e.target.value)}>
              <option>Ordinaria</option>
              <option>Extraordinaria</option>
            </select>
          )}
        </Field>
        <Field label="Número" error={errors.number}>
          {(id) => <input id={id} inputMode="numeric" value={form.number} onChange={(e) => set('number')(e.target.value)} />}
        </Field>
        <Field label="Año de la sesión" error={errors.year}>
          {(id) => <input id={id} inputMode="numeric" value={form.year} onChange={(e) => set('year')(e.target.value)} />}
        </Field>
        <Field label="Tema" error={errors.topic} hint="Obligatorio en sesiones extraordinarias">
          {(id) => <input id={id} value={form.topic} onChange={(e) => set('topic')(e.target.value)} />}
        </Field>
        <Field label="Fechas" error={errors.date_status}>
          {(id) => (
            <select id={id} value={form.date_status} onChange={(e) => set('date_status')(e.target.value)}>
              <option>Por confirmar</option>
              <option>Tentativas</option>
              <option>Confirmadas</option>
            </select>
          )}
        </Field>
        {form.date_status !== 'Por confirmar' && (
          <>
            <Field label="Inicio" error={errors.starts_on}>
              {(id) => <input id={id} type="date" value={form.starts_on} onChange={(e) => set('starts_on')(e.target.value)} />}
            </Field>
            <Field label="Término" error={errors.ends_on}>
              {(id) => <input id={id} type="date" value={form.ends_on} onChange={(e) => set('ends_on')(e.target.value)} />}
            </Field>
          </>
        )}
        <Alert feedback={feedback} />
        {notice && <p role="status">{notice}</p>}
        <div className="actions">
          <button type="submit">{editing ? 'Guardar cambios' : 'Guardar sesión'}</button>
          {editing && (
            <button type="button" onClick={reset}>
              Cancelar
            </button>
          )}
        </div>
      </form>
    </section>
  )
}
