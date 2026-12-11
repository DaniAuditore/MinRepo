import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { createTag, listTags, type Tag } from '../../api/versions'
import type { Account } from '../identity/account'
import { Alert, Field, feedbackOf, toText, type Feedback } from '../shared/forms'

/** CU-08 A3/A5: Dirección maintains the catalog; everyone selects from it. */
export function TagsView({ account }: { account: Account }) {
  const [tags, setTags] = useState<Tag[]>([])
  const [name, setName] = useState('')
  const [feedback, setFeedback] = useState<Feedback>(null)
  const [busy, setBusy] = useState(false)

  const refresh = useCallback(async () => {
    try {
      setTags(await listTags())
    } catch (error) {
      setFeedback(feedbackOf(error))
    }
  }, [])

  useEffect(() => {
    void refresh()
  }, [refresh])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setFeedback(null)
    try {
      await createTag(toText(name))
      setName('')
      await refresh()
    } catch (error) {
      setFeedback(feedbackOf(error))
    } finally {
      setBusy(false)
    }
  }

  return (
    <>
      <h1>Catálogo de etiquetas</h1>
      <Alert feedback={feedback} />
      {account.role === 'Dirección' ? (
        <form aria-label="Crear etiqueta" onSubmit={(event) => void submit(event)}>
          <fieldset disabled={busy}>
            <Field label="Nueva etiqueta" error={feedback?.fields.name}>
              {(id) => <input id={id} value={name} maxLength={80} onChange={(e) => setName(e.target.value)} />}
            </Field>
            <button type="submit">Crear etiqueta</button>
          </fieldset>
        </form>
      ) : (
        <p>Solo Dirección mantiene el catálogo; las etiquetas se aplican al editar una ficha con tarea activa.</p>
      )}
      {tags.length === 0 ? <p>El catálogo está vacío.</p> : (
        <ul>{tags.map((tag) => <li key={tag.id}>{tag.name}</li>)}</ul>
      )}
    </>
  )
}
