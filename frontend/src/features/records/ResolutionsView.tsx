import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { addPeriod, createResolution, listResolutions, type Resolution } from '../../api/records'
import {
  Alert,
  Field,
  ITEMS,
  PeriodFields,
  SENSITIVITIES,
  feedbackOf,
  newKey,
  toNumber,
  type Feedback,
} from '../shared/forms'

type DirectForm = {
  name: string
  item: string
  context: string
  reference: string
  sensitivity: string
  year: string
  session: string
}
const emptyDirect: DirectForm = { name: '', item: '', context: '', reference: '', sensitivity: '', year: '', session: '' }

function PeriodForm(props: { resolution: Resolution; onAdded: () => void }) {
  const [year, setYear] = useState('')
  const [session, setSession] = useState('')
  const [feedback, setFeedback] = useState<Feedback>(null)

  async function add(event: FormEvent) {
    event.preventDefault()
    setFeedback(null)
    try {
      await addPeriod(props.resolution.id, { year: toNumber(year), session_id: session || null })
      props.onAdded()
    } catch (error) {
      setFeedback(feedbackOf(error))
    }
  }

  return (
    <form onSubmit={(e) => void add(e)} aria-label={`Nuevo período de ${props.resolution.name}`} className="panel">
      <PeriodFields year={year} sessionId={session} onYear={setYear} onSession={setSession} errors={feedback?.fields} />
      <Alert feedback={feedback} />
      <button type="submit">Agregar versión</button>
    </form>
  )
}

export function ResolutionsView() {
  const [resolutions, setResolutions] = useState<Resolution[]>([])
  const [loadError, setLoadError] = useState<Feedback>(null)
  const [form, setForm] = useState<DirectForm>(emptyDirect)
  const [key, setKey] = useState(newKey)
  const [feedback, setFeedback] = useState<Feedback>(null)
  const [adding, setAdding] = useState<string | null>(null)
  const [notice, setNotice] = useState('')

  const load = useCallback(async () => {
    try {
      setResolutions(await listResolutions())
      setLoadError(null)
    } catch (error) {
      setLoadError(feedbackOf(error))
    }
  }, [])

  useEffect(() => {
    void load()
  }, [load])

  const set = (name: keyof DirectForm) => (value: string) => setForm((current) => ({ ...current, [name]: value }))

  async function create(event: FormEvent) {
    event.preventDefault()
    setFeedback(null)
    setNotice('')
    try {
      await createResolution({
        operation_key: key,
        name: form.name,
        item: form.item,
        context: form.context,
        reference: form.reference,
        sensitivity: form.sensitivity || null,
        year: toNumber(form.year),
        session_id: form.session || null,
      })
      setForm(emptyDirect)
      setKey(newKey())
      setNotice('Resolución creada con su primera versión Editable (sin certificar).')
      await load()
    } catch (error) {
      setFeedback(feedbackOf(error))
    }
  }

  async function added() {
    setAdding(null)
    setNotice('Versión de período agregada en estado Editable.')
    await load()
  }

  const errors = feedback?.fields ?? {}
  return (
    <section aria-labelledby="resolutions-heading">
      <h1 id="resolutions-heading">Resoluciones y períodos</h1>
      <p>Solo se muestran las resoluciones que la cuenta actual puede consultar.</p>
      <Alert feedback={loadError} />
      {notice && <p role="status">{notice}</p>}
      <ul className="records">
        {resolutions.map((resolution) => (
          <li key={resolution.id}>
            <strong>{resolution.name}</strong> · ítem {resolution.item} · sensibilidad {resolution.sensitivity}
            {resolution.locked && ' · bloqueada'}
            <ul>
              {resolution.versions.map((version) => (
                <li key={version.id}>
                  {version.year} · {version.session_label} · {version.work_state}
                </li>
              ))}
            </ul>
            <button
              type="button"
              aria-label={`Agregar período a ${resolution.name}`}
              onClick={() => setAdding(adding === resolution.id ? null : resolution.id)}
            >
              Agregar período
            </button>
            {adding === resolution.id && <PeriodForm resolution={resolution} onAdded={() => void added()} />}
          </li>
        ))}
      </ul>

      <form onSubmit={(e) => void create(e)} aria-label="Alta directa">
        <h2>Alta directa (Dirección)</h2>
        <Field label="Nombre" error={errors.name}>
          {(id) => <input id={id} value={form.name} onChange={(e) => set('name')(e.target.value)} />}
        </Field>
        <Field label="Ítem" error={errors.item}>
          {(id) => (
            <select id={id} value={form.item} onChange={(e) => set('item')(e.target.value)}>
              <option value="">Seleccione</option>
              {ITEMS.map((item) => (
                <option key={item}>{item}</option>
              ))}
            </select>
          )}
        </Field>
        <Field label="Contexto" error={errors.context}>
          {(id) => <textarea id={id} value={form.context} onChange={(e) => set('context')(e.target.value)} />}
        </Field>
        <Field label="Referencia" error={errors.reference}>
          {(id) => <input id={id} value={form.reference} onChange={(e) => set('reference')(e.target.value)} />}
        </Field>
        <Field label="Sensibilidad" error={errors.sensitivity}>
          {(id) => (
            <select id={id} value={form.sensitivity} onChange={(e) => set('sensitivity')(e.target.value)}>
              <option value="">Sin fijar</option>
              {SENSITIVITIES.map((level) => (
                <option key={level}>{level}</option>
              ))}
            </select>
          )}
        </Field>
        <PeriodFields year={form.year} sessionId={form.session} onYear={set('year')} onSession={set('session')} errors={errors} />
        <Alert feedback={feedback} />
        <button type="submit">Crear resolución</button>
      </form>
    </section>
  )
}
