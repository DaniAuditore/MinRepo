import { useEffect, useId, useState, type ReactNode } from 'react'
import { errorOf } from '../../api/http'
import { listSessions, sessionLabel, type CdhSession } from '../../api/records'

export const ITEMS = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']
export const SENSITIVITIES = ['baja', 'media', 'alta']

export type Feedback = { message: string; fields: Record<string, string> } | null

export function feedbackOf(error: unknown): Feedback {
  const failure = errorOf(error)
  return { message: failure.message, fields: failure.fields }
}

export const newKey = () => crypto.randomUUID()
export const toNumber = (value: string) => (value.trim() === '' ? null : Number(value))
export const toText = (value: string) => (value.trim() === '' ? null : value.trim())

export function Field(props: { label: string; error?: string; hint?: string; children: (id: string) => ReactNode }) {
  const id = useId()
  return (
    <div className="field">
      <label htmlFor={id}>{props.label}</label>
      {props.children(id)}
      {props.hint && <small>{props.hint}</small>}
      {props.error && <span className="field-error">{props.error}</span>}
    </div>
  )
}

export function Alert({ feedback }: { feedback: Feedback }) {
  return feedback ? <p role="alert">{feedback.message}</p> : null
}

/** Year plus a session chosen among the existing sessions of that year. */
export function PeriodFields(props: {
  year: string
  sessionId: string
  onYear: (year: string) => void
  onSession: (id: string) => void
  errors?: Record<string, string>
  hint?: string
}) {
  const [sessions, setSessions] = useState<CdhSession[]>([])
  const { year } = props

  useEffect(() => {
    if (!/^\d{4}$/.test(year)) return
    let active = true
    listSessions(Number(year)).then(
      (found) => active && setSessions(found),
      () => active && setSessions([]),
    )
    return () => {
      active = false
    }
  }, [year])

  const options = /^\d{4}$/.test(year) ? sessions : []
  return (
    <>
      <Field label="Año del período" error={props.errors?.year} hint={props.hint}>
        {(id) => (
          <input id={id} inputMode="numeric" value={props.year} onChange={(e) => props.onYear(e.target.value)} />
        )}
      </Field>
      <Field label="Sesión del período" error={props.errors?.session_id}>
        {(id) => (
          <select id={id} value={props.sessionId} onChange={(e) => props.onSession(e.target.value)}>
            <option value="">Sin sesión</option>
            {options.map((s) => (
              <option key={s.id} value={s.id}>
                {sessionLabel(s)}
              </option>
            ))}
          </select>
        )}
      </Field>
    </>
  )
}
