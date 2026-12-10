import { useCallback, useEffect, useState, type FormEvent } from 'react'
import {
  correctRequest,
  decideRequest,
  listRequests,
  submitRequest,
  type ClassificationRequest,
  type DecisionPayload,
} from '../../api/records'
import {
  Alert,
  Field,
  ITEMS,
  PeriodFields,
  SENSITIVITIES,
  feedbackOf,
  newKey,
  toNumber,
  toText,
  type Feedback,
} from '../shared/forms'

type RequestForm = { name: string; item: string; context: string; reference: string; year: string; session: string }
const emptyRequest: RequestForm = { name: '', item: '', context: '', reference: '', year: '', session: '' }

const DECIDED: Record<DecisionPayload['decision'], string> = {
  aprobar: 'Solicitud aprobada: resolución y primera versión Editable creadas.',
  devolver: 'Solicitud devuelta al autor.',
  rechazar: 'Solicitud rechazada.',
}

function DecisionPanel(props: { request: ClassificationRequest; onDone: (message: string) => void }) {
  const { request } = props
  const [sensitivity, setSensitivity] = useState('')
  const [year, setYear] = useState(request.year === null ? '' : String(request.year))
  const [session, setSession] = useState(request.session_id ?? '')
  const [observation, setObservation] = useState('')
  const [feedback, setFeedback] = useState<Feedback>(null)

  async function decide(decision: DecisionPayload['decision']) {
    setFeedback(null)
    try {
      const result = await decideRequest(request.id, {
        decision,
        expected_revision: request.revision,
        observation: toText(observation),
        sensitivity: sensitivity || null,
        year: toNumber(year),
        session_id: session || null,
      })
      props.onDone(result.replayed ? 'La aprobación ya estaba registrada; no se duplicó el alta.' : DECIDED[decision])
    } catch (error) {
      setFeedback(feedbackOf(error))
    }
  }

  const errors = feedback?.fields ?? {}
  return (
    <fieldset aria-label="Decisión de Dirección" className="panel">
      <legend>Decidir «{request.name}»</legend>
      <Field label="Sensibilidad" error={errors.sensitivity}>
        {(id) => (
          <select id={id} value={sensitivity} onChange={(e) => setSensitivity(e.target.value)}>
            <option value="">Sin fijar</option>
            {SENSITIVITIES.map((level) => (
              <option key={level}>{level}</option>
            ))}
          </select>
        )}
      </Field>
      <PeriodFields year={year} sessionId={session} onYear={setYear} onSession={setSession} errors={errors} />
      <Field label="Observación" error={errors.observation} hint="Obligatoria para devolver o rechazar">
        {(id) => <textarea id={id} value={observation} onChange={(e) => setObservation(e.target.value)} />}
      </Field>
      <Alert feedback={feedback} />
      <div className="actions">
        <button type="button" onClick={() => void decide('aprobar')}>Aprobar</button>
        <button type="button" onClick={() => void decide('devolver')}>Devolver</button>
        <button type="button" onClick={() => void decide('rechazar')}>Rechazar</button>
      </div>
    </fieldset>
  )
}

export function RequestsView() {
  const [requests, setRequests] = useState<ClassificationRequest[]>([])
  const [loadError, setLoadError] = useState<Feedback>(null)
  const [form, setForm] = useState<RequestForm>(emptyRequest)
  const [key, setKey] = useState(newKey)
  const [editing, setEditing] = useState<ClassificationRequest | null>(null)
  const [deciding, setDeciding] = useState<string | null>(null)
  const [feedback, setFeedback] = useState<Feedback>(null)
  const [notice, setNotice] = useState('')

  const load = useCallback(async () => {
    try {
      setRequests(await listRequests())
      setLoadError(null)
    } catch (error) {
      setLoadError(feedbackOf(error))
    }
  }, [])

  useEffect(() => {
    void load()
  }, [load])

  const set = (name: keyof RequestForm) => (value: string) => setForm((current) => ({ ...current, [name]: value }))

  function correct(request: ClassificationRequest) {
    setEditing(request)
    setDeciding(null)
    setFeedback(null)
    setForm({
      name: request.name,
      item: request.item,
      context: request.context,
      reference: request.reference,
      year: request.year === null ? '' : String(request.year),
      session: request.session_id ?? '',
    })
  }

  async function send(event: FormEvent) {
    event.preventDefault()
    setFeedback(null)
    setNotice('')
    const body = {
      name: form.name,
      item: form.item,
      context: form.context,
      reference: form.reference,
      year: toNumber(form.year),
      session_id: form.session || null,
    }
    try {
      if (editing) {
        await correctRequest(editing.id, { ...body, expected_revision: editing.revision })
        setNotice('Corrección reenviada: la solicitud vuelve a revisión.')
      } else {
        await submitRequest({ ...body, operation_key: key })
        setNotice('Solicitud enviada para decisión de Dirección.')
      }
      setForm(emptyRequest)
      setEditing(null)
      setKey(newKey())
      await load()
    } catch (error) {
      // Keep the same operation key: a retry after an uncertain reply cannot duplicate.
      setFeedback(feedbackOf(error))
    }
  }

  async function decided(message: string) {
    setDeciding(null)
    setNotice(message)
    await load()
  }

  const errors = feedback?.fields ?? {}
  const current = requests.find((request) => request.id === deciding)
  return (
    <section aria-labelledby="requests-heading">
      <h1 id="requests-heading">Solicitudes de clasificación</h1>
      <Alert feedback={loadError} />
      {notice && <p role="status">{notice}</p>}
      <ul className="records">
        {requests.map((request) => (
          <li key={request.id}>
            {request.name} · ítem {request.item} · {request.status} (rev. {request.revision})
            {request.status === 'Devuelta' && (
              <button type="button" aria-label={`Corregir ${request.name}`} onClick={() => correct(request)}>
                Corregir
              </button>
            )}
            {request.status === 'Pendiente' && (
              <button type="button" aria-label={`Decidir ${request.name}`} onClick={() => setDeciding(request.id)}>
                Decidir
              </button>
            )}
          </li>
        ))}
      </ul>
      {current && <DecisionPanel key={current.id} request={current} onDone={(m) => void decided(m)} />}

      <form onSubmit={(e) => void send(e)} aria-label="Solicitud de clasificación">
        <h2>{editing ? `Corregir «${editing.name}»` : 'Nueva solicitud'}</h2>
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
        <PeriodFields
          year={form.year}
          sessionId={form.session}
          onYear={set('year')}
          onSession={set('session')}
          errors={errors}
          hint="Opcional al solicitar; Dirección lo exige antes de aprobar"
        />
        <Alert feedback={feedback} />
        <div className="actions">
          <button type="submit">{editing ? 'Reenviar corrección' : 'Enviar solicitud'}</button>
        </div>
      </form>
    </section>
  )
}
