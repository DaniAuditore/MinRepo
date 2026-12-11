import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { api, errorOf } from '../../api/http'

type Tag = { id: string; name: string }
type Draft = { number: number; content: Record<string, string | boolean | Tag[]> }

const TEXT_FIELDS = [
  ['summary', 'Resumen'],
  ['periodicity', 'Periodicidad'],
  ['core_group_composition', 'Composición del Core Group'],
  ['adopted_nomenclature', 'Nomenclatura adoptada'],
  ['historical_draft', 'Borrador histórico'],
  ['historical_draft_reason', 'Motivo si el borrador histórico no está disponible'],
  ['institutional_dialogue', 'Diálogo MISGIN–DIDEHU'],
  ['institutional_dialogue_reason', 'Motivo si el diálogo no está disponible'],
] as const

const valueOf = (value: Draft['content'][string] | undefined) =>
  typeof value === 'string' ? value : ''

function yesNo(value: Draft['content'][string] | undefined) {
  if (typeof value !== 'boolean') return ''
  return value ? 'yes' : 'no'
}

function WorkForm({ draft, tags, onSave, busy }: {
  draft: Draft; tags: Tag[]; onSave: (changes: object) => void; busy: boolean
}) {
  const { content } = draft
  const selected = new Set(Array.isArray(content.tags) ? content.tags.map((tag) => tag.id) : [])
  const [adoption, setAdoption] = useState(valueOf(content.adoption))
  const [vote, setVote] = useState(valueOf(content.chile_vote))

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    const changes: Record<string, unknown> = Object.fromEntries(
      TEXT_FIELDS.map(([name]) => [name, String(data.get(name) ?? '').trim() || null]),
    )
    for (const name of ['chile_core_group', 'co_sponsorship']) {
      const value = data.get(name)
      changes[name] = value ? value === 'yes' : null
    }
    changes.state = data.get('state') || null
    changes.adoption = adoption || null
    changes.chile_vote = adoption === 'Votación' ? vote || null : null
    changes.vote_reason = adoption === 'Votación' && vote === 'No aplica' ? data.get('vote_reason') : null
    changes.tag_ids = data.getAll('tags')
    onSave(changes)
  }

  return (
    <form onSubmit={submit}>
      <fieldset disabled={busy}>
        <legend>Revisión {draft.number}</legend>
        {TEXT_FIELDS.map(([name, label]) => (
          <label key={name}>{label} <textarea name={name} maxLength={4000} defaultValue={valueOf(content[name])} /></label>
        ))}
        {[['chile_core_group', 'Chile integra el Core Group'], ['co_sponsorship', 'Copatrocinio de Chile']].map(([name, label]) => (
          <label key={name}>{label} <select name={name} defaultValue={yesNo(content[name])}>
            <option value="">Pendiente</option><option value="yes">Sí</option><option value="no">No</option>
          </select></label>
        ))}
        <label>Estado del período <select name="state" defaultValue={valueOf(content.state)}>
          <option value="">Pendiente</option><option>Activa</option><option>Inactiva</option><option>Fusionada</option>
        </select></label>
        <label>Adopción <select value={adoption} onChange={(event) => setAdoption(event.target.value)}>
          <option value="">Pendiente</option><option>Consenso</option><option>Votación</option>
        </select></label>
        {adoption === 'Votación' && <>
          <label>Voto de Chile <select value={vote} onChange={(event) => setVote(event.target.value)}>
            <option value="">Pendiente</option><option>A favor</option><option>En contra</option><option>Abstención</option><option>No aplica</option>
          </select></label>
          {vote === 'No aplica' && <label>Motivo del voto no aplicable
            <textarea name="vote_reason" required maxLength={4000} defaultValue={valueOf(content.vote_reason)} />
          </label>}
        </>}
        <fieldset>
          <legend>Etiquetas temáticas</legend>
          {tags.map((tag) => <label key={tag.id}>
            <input type="checkbox" name="tags" value={tag.id} defaultChecked={selected.has(tag.id)} /> {tag.name}
          </label>)}
        </fieldset>
        <button type="submit">Guardar revisión</button>
      </fieldset>
    </form>
  )
}

export function VersionEditor({ versionId }: { versionId: string }) {
  const [draft, setDraft] = useState<Draft>()
  const [tags, setTags] = useState<Tag[]>([])
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [reload, setReload] = useState(0)
  const path = `/api/versions/${versionId}/work`

  useEffect(() => {
    let ignore = false
    void Promise.all([api<Draft>(path), api<Tag[]>('/api/tags')])
      .then(([work, catalog]) => {
        if (!ignore) { setDraft(work); setTags(catalog) }
      })
      .catch((failure: unknown) => { if (!ignore) setError(errorOf(failure).message) })
    return () => { ignore = true }
  }, [path, reload])

  async function save(changes: object) {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const updated = await api<Draft>(path, { method: 'PUT', body: {
        expected_revision: draft?.number, changes,
      } })
      setDraft(updated)
      setNotice(`Revisión ${updated.number} guardada.`)
    } catch (failure) {
      const result = errorOf(failure)
      setError([result.message, ...Object.values(result.fields)].join(' · '))
    } finally {
      setBusy(false)
    }
  }

  function refresh() {
    setDraft(undefined)
    setError('')
    setNotice('')
    setReload((number) => number + 1)
  }

  return (
    <section aria-label="Borrador por período">
      <h3>Borrador por período</h3>
      {error && <p role="alert">{error}</p>}
      {notice && <p role="status">{notice}</p>}
      {draft && <WorkForm key={draft.number} draft={draft} tags={tags} busy={busy} onSave={(changes) => void save(changes)} />}
      {error && <button disabled={busy} onClick={refresh}>Recargar revisión</button>}
    </section>
  )
}

export function TagCatalog() {
  const [tags, setTags] = useState<Tag[]>([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  useEffect(() => {
    let ignore = false
    void api<Tag[]>('/api/tags')
      .then((result) => { if (!ignore) setTags(result) })
      .catch((failure: unknown) => { if (!ignore) setError(errorOf(failure).message) })
    return () => { ignore = true }
  }, [])

  async function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const body = Object.fromEntries(new FormData(form))
    setBusy(true)
    setError('')
    try {
      const tag = await api<Tag>('/api/tags', { method: 'POST', body })
      setTags((current) => [...current, tag])
      form.reset()
    } catch (failure) {
      setError(errorOf(failure).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <section aria-label="Catálogo de etiquetas">
      <h2>Catálogo de etiquetas</h2>
      {error && <p role="alert">{error}</p>}
      <ul>{tags.map((tag) => <li key={tag.id}>{tag.name}</li>)}</ul>
      <form onSubmit={(event) => void create(event)}>
        <fieldset disabled={busy}>
          <label>Nombre de etiqueta <input name="name" required maxLength={120} /></label>
          <button type="submit">Crear etiqueta</button>
        </fieldset>
      </form>
    </section>
  )
}
