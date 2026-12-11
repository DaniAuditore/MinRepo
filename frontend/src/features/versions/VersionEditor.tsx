import { useCallback, useEffect, useState, type FormEvent } from 'react'
import {
  getRevision,
  getVersion,
  listTags,
  saveContent,
  type Ficha,
  type RevisionDetail,
  type Tag,
  type VersionDetail,
} from '../../api/versions'
import { errorOf } from '../../api/http'
import { Alert, Field, feedbackOf, newKey, toText, type Feedback } from '../shared/forms'

/**
 * CU-08: edit the record (ficha) of an assigned version. The server decides
 * access, the active task, the Editable state and revision conflicts; the
 * view only reflects `editable_by_me` and shows the replies as returned.
 */

const PERIOD_STATES = ['activa', 'inactiva', 'fusionada']
const ADOPTIONS = ['Votación', 'Consenso']
const VOTES = ['A favor', 'En contra', 'Abstención', 'No aplica']

const TEXTS = [
  ['resumen', 'Resumen', 'area'],
  ['periodicidad', 'Periodicidad', 'line'],
  ['composicion_core_group', 'Composición del Core Group', 'line'],
  ['nomenclatura_adoptada', 'Nomenclatura adoptada', 'line'],
  ['borrador', 'Borrador histórico', 'line'],
  ['dialogo', 'Diálogo MISGIN–DIDEHU', 'area'],
] as const

const LABELS: Record<string, string> = {
  estado: 'Estado del período',
  chile_core_group: 'Chile en Core Group',
  copatrocinio: 'Copatrocinio',
  adopcion: 'Adopción',
  voto: 'Voto de Chile',
  voto_motivo: 'Motivo de No aplica',
  ...Object.fromEntries(TEXTS.map(([key, label]) => [key, label])),
}

type Draft = Record<string, string>

const flagText = (value: boolean | null | undefined) => (value === true ? 'si' : value === false ? 'no' : '')
const textFlag = (value: string) => (value === 'si' ? true : value === 'no' ? false : null)

function draftOf(content: Ficha): Draft {
  const draft: Draft = {}
  for (const [key, value] of Object.entries(content)) {
    draft[key] = typeof value === 'boolean' || value === null ? flagText(value) : String(value ?? '')
  }
  draft.chile_core_group = flagText(content.chile_core_group)
  draft.copatrocinio = flagText(content.copatrocinio)
  return draft
}

function fichaOf(draft: Draft): Ficha {
  const votacion = draft.adopcion === 'Votación'
  const vote = votacion ? draft.voto || null : null
  return {
    estado: draft.estado || null,
    resumen: toText(draft.resumen ?? ''),
    periodicidad: toText(draft.periodicidad ?? ''),
    chile_core_group: textFlag(draft.chile_core_group ?? ''),
    composicion_core_group: toText(draft.composicion_core_group ?? ''),
    copatrocinio: textFlag(draft.copatrocinio ?? ''),
    nomenclatura_adoptada: toText(draft.nomenclatura_adoptada ?? ''),
    borrador: toText(draft.borrador ?? ''),
    adopcion: draft.adopcion || null,
    voto: vote,
    voto_motivo: vote === 'No aplica' ? toText(draft.voto_motivo ?? '') : null,
    dialogo: toText(draft.dialogo ?? ''),
  }
}

function describe(content: Ficha): string[] {
  return Object.entries(content)
    .filter(([, value]) => value !== null && value !== undefined && value !== '')
    .map(([key, value]) => `${LABELS[key] ?? key}: ${typeof value === 'boolean' ? (value ? 'Sí' : 'No') : value}`)
}

function RevisionView({ revision }: { revision: RevisionDetail }) {
  const lines = describe(revision.content)
  return (
    <div aria-label={`Revisión ${revision.number}`}>
      <h4>{`Revisión ${revision.number} · ${revision.author_identifier}`}</h4>
      {lines.length === 0 ? <p>Sin contenido registrado.</p> : (
        <ul>{lines.map((line) => <li key={line}>{line}</li>)}</ul>
      )}
      <p>Etiquetas: {revision.tags.length ? revision.tags.map((t) => t.name).join(', ') : 'sin etiquetar'}</p>
    </div>
  )
}

const stamp = (iso: string) => new Date(iso).toLocaleString('es-CL')

export function VersionEditor({ versionId }: { versionId: string }) {
  const [version, setVersion] = useState<VersionDetail>()
  const [catalog, setCatalog] = useState<Tag[]>([])
  const [draft, setDraft] = useState<Draft>({})
  const [selected, setSelected] = useState<string[]>([])
  const [key, setKey] = useState(newKey)
  const [feedback, setFeedback] = useState<Feedback>(null)
  const [conflict, setConflict] = useState(false)
  const [busy, setBusy] = useState(false)
  const [earlier, setEarlier] = useState<RevisionDetail>()

  const show = useCallback((detail: VersionDetail) => {
    setVersion(detail)
    setDraft(draftOf(detail.content))
    setSelected(detail.tags.map((tag) => tag.id))
  }, [])

  const load = useCallback(async () => {
    setFeedback(null)
    setConflict(false)
    try {
      show(await getVersion(versionId))
    } catch (error) {
      setFeedback(feedbackOf(error))
    }
  }, [show, versionId])

  useEffect(() => {
    void load()
    listTags().then(setCatalog, () => setCatalog([]))
  }, [load])

  if (!version) return <Alert feedback={feedback} />

  const set = (name: string) => (value: string) => setDraft((d) => ({ ...d, [name]: value }))
  const toggle = (id: string) =>
    setSelected((current) => (current.includes(id) ? current.filter((t) => t !== id) : [...current, id]))

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!version) return
    setBusy(true)
    setFeedback(null)
    setConflict(false)
    try {
      // The same operation key is kept until the server confirms (CU-08 F3).
      show(await saveContent(version.id, {
        operation_key: key,
        expected_revision: version.revision,
        content: fichaOf(draft),
        tag_ids: selected,
      }))
      setKey(newKey())
    } catch (error) {
      const failure = feedbackOf(error)
      setFeedback(failure)
      setConflict(errorOf(error).status === 409)
    } finally {
      setBusy(false)
    }
  }

  async function consult(number: number) {
    try {
      setEarlier(await getRevision(version!.id, number))
    } catch (error) {
      setFeedback(feedbackOf(error))
    }
  }

  const errors = feedback?.fields ?? {}
  const readOnly = !version.editable_by_me
  const votacion = draft.adopcion === 'Votación'

  return (
    <section aria-labelledby="ficha-heading">
      <h3 id="ficha-heading">{`Ficha de ${version.resolution_name} ${version.year} · ${version.session_label}`}</h3>
      <p>{`${version.work_state} · revisión ${version.revision} · ${version.author_identifier}`}</p>
      {readOnly && (
        <p>Solo lectura: para editar se requiere una tarea activa propia sobre esta versión y estado Editable.</p>
      )}
      <Alert feedback={feedback} />
      {conflict && (
        <button type="button" onClick={() => void load()}>Cargar versión actual</button>
      )}
      <form aria-label="Editar ficha" onSubmit={(event) => void save(event)}>
        <fieldset disabled={readOnly || busy}>
          <Field label={LABELS.estado} error={errors.estado}>
            {(id) => (
              <select id={id} value={draft.estado ?? ''} onChange={(e) => set('estado')(e.target.value)}>
                <option value="">Sin indicar</option>
                {PERIOD_STATES.map((s) => <option key={s} value={s}>{s}</option>)}
              </select>
            )}
          </Field>
          {TEXTS.map(([name, label, kind]) => (
            <Field key={name} label={label} error={errors[name]}>
              {(id) => kind === 'area' ? (
                <textarea id={id} value={draft[name] ?? ''} onChange={(e) => set(name)(e.target.value)} />
              ) : (
                <input id={id} value={draft[name] ?? ''} onChange={(e) => set(name)(e.target.value)} />
              )}
            </Field>
          ))}
          {(['chile_core_group', 'copatrocinio'] as const).map((name) => (
            <Field key={name} label={LABELS[name]} error={errors[name]}>
              {(id) => (
                <select id={id} value={draft[name] ?? ''} onChange={(e) => set(name)(e.target.value)}>
                  <option value="">Sin indicar</option>
                  <option value="si">Sí</option>
                  <option value="no">No</option>
                </select>
              )}
            </Field>
          ))}
          <Field label={LABELS.adopcion} error={errors.adopcion}>
            {(id) => (
              <select id={id} value={draft.adopcion ?? ''} onChange={(e) => set('adopcion')(e.target.value)}>
                <option value="">Sin indicar</option>
                {ADOPTIONS.map((a) => <option key={a} value={a}>{a}</option>)}
              </select>
            )}
          </Field>
          <Field label={LABELS.voto} error={errors.voto} hint="Solo con adopción por Votación (RN-07).">
            {(id) => (
              <select id={id} disabled={!votacion} value={votacion ? draft.voto ?? '' : ''} onChange={(e) => set('voto')(e.target.value)}>
                <option value="">Sin indicar</option>
                {VOTES.map((v) => <option key={v} value={v}>{v}</option>)}
              </select>
            )}
          </Field>
          {votacion && draft.voto === 'No aplica' && (
            <Field label={LABELS.voto_motivo} error={errors.voto_motivo}>
              {(id) => <input id={id} value={draft.voto_motivo ?? ''} onChange={(e) => set('voto_motivo')(e.target.value)} />}
            </Field>
          )}
          <fieldset>
            <legend>Etiquetas</legend>
            {catalog.length === 0 && <p>No hay etiquetas en el catálogo.</p>}
            {catalog.map((tag) => (
              <label key={tag.id}>
                <input type="checkbox" checked={selected.includes(tag.id)} onChange={() => toggle(tag.id)} />
                {tag.name}
              </label>
            ))}
            {errors.tag_ids && <span className="field-error">{errors.tag_ids}</span>}
          </fieldset>
          {!readOnly && <button type="submit">Guardar revisión</button>}
        </fieldset>
      </form>
      <h4>Historial de revisiones</h4>
      <ul>
        {version.history.map((h) => (
          <li key={h.number}>
            {`r${h.number} · ${h.author_identifier} · ${stamp(h.created_at)} `}
            {h.number !== version.revision && (
              <button type="button" onClick={() => void consult(h.number)}>{`Ver r${h.number}`}</button>
            )}
          </li>
        ))}
      </ul>
      {earlier && <RevisionView revision={earlier} />}
    </section>
  )
}
