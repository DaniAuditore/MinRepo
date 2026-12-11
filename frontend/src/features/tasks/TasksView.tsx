import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { listResolutions, type Resolution } from '../../api/records'
import {
  closeOwnTask,
  createTask,
  getTask,
  listCandidates,
  listTasks,
  reportCompletion,
  reportProgress,
  reviewTask,
  type Candidate,
  type Task,
  type TaskDetail,
} from '../../api/tasks'
import type { Account } from '../identity/account'
import { Alert, Field, feedbackOf, newKey, toText, type Feedback } from '../shared/forms'
import { VersionEditor } from '../versions/VersionEditor'

/**
 * CU-18 (assign and follow tasks) and CU-19 (review and close tasks).
 * The view only chooses which controls to offer; the server authorizes every
 * operation and its denials are shown as returned.
 */

const PRACTICANTES = ['ACADE', 'Pregrado']
const STAFF = ['Dirección', 'Funcionario']
const PRIORITIES = ['alta', 'media', 'baja']

const taskLabel = (task: Task) => `${task.title} · ${task.assignee_identifier} · ${task.status}`

type Draft = {
  title: string
  description: string
  priority: string
  assignee: string
  object: string
  dueDate: string
}
const EMPTY: Draft = { title: '', description: '', priority: '', assignee: '', object: '', dueDate: '' }

function AssignForm({ onCreated }: { onCreated: (task: Task) => void }) {
  const [candidates, setCandidates] = useState<Candidate[]>([])
  const [resolutions, setResolutions] = useState<Resolution[]>([])
  const [draft, setDraft] = useState<Draft>(EMPTY)
  const [key, setKey] = useState(newKey)
  const [feedback, setFeedback] = useState<Feedback>(null)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    let active = true
    Promise.all([listCandidates(), listResolutions()]).then(
      ([people, records]) => {
        if (!active) return
        setCandidates(people)
        setResolutions(records)
      },
      (error: unknown) => active && setFeedback(feedbackOf(error)),
    )
    return () => {
      active = false
    }
  }, [])

  const set = (name: keyof Draft) => (value: string) => setDraft((d) => ({ ...d, [name]: value }))

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const [objectType, objectId] = draft.object ? draft.object.split(':') : [null, null]
    setBusy(true)
    setFeedback(null)
    try {
      // The same operation key is kept until the server confirms (CU-18 F3).
      const task = await createTask({
        operation_key: key,
        title: toText(draft.title),
        description: toText(draft.description),
        priority: draft.priority || null,
        assignee_id: draft.assignee || null,
        object_type: objectType,
        object_id: objectId,
        due_date: draft.dueDate || null,
      })
      setDraft(EMPTY)
      setKey(newKey())
      onCreated(task)
    } catch (error) {
      setFeedback(feedbackOf(error))
    } finally {
      setBusy(false)
    }
  }

  const errors = feedback?.fields ?? {}
  return (
    <form aria-label="Asignar tarea" onSubmit={(event) => void submit(event)}>
      <h2>Asignar tarea</h2>
      <Alert feedback={feedback} />
      <fieldset disabled={busy}>
        <Field label="Título" error={errors.title}>
          {(id) => <input id={id} value={draft.title} onChange={(e) => set('title')(e.target.value)} />}
        </Field>
        <Field label="Descripción" error={errors.description}>
          {(id) => (
            <textarea id={id} value={draft.description} onChange={(e) => set('description')(e.target.value)} />
          )}
        </Field>
        <Field label="Prioridad" error={errors.priority}>
          {(id) => (
            <select id={id} value={draft.priority} onChange={(e) => set('priority')(e.target.value)}>
              <option value="">Seleccione</option>
              {PRIORITIES.map((p) => (
                <option key={p} value={p}>{p}</option>
              ))}
            </select>
          )}
        </Field>
        <Field label="Responsable" error={errors.assignee_id}>
          {(id) => (
            <select id={id} value={draft.assignee} onChange={(e) => set('assignee')(e.target.value)}>
              <option value="">Seleccione</option>
              {candidates.map((c) => (
                <option key={c.id} value={c.id}>{`${c.identifier} · ${c.role}`}</option>
              ))}
            </select>
          )}
        </Field>
        <Field label="Objeto de trabajo" error={errors.object_id ?? errors.object_type}>
          {(id) => (
            <select id={id} value={draft.object} onChange={(e) => set('object')(e.target.value)}>
              <option value="">Seleccione</option>
              {resolutions.map((r) => [
                <option key={r.id} value={`resolution:${r.id}`}>{`Resolución: ${r.name}`}</option>,
                ...r.versions.map((v) => (
                  <option key={v.id} value={`version:${v.id}`}>
                    {`Versión: ${r.name} ${v.year} · ${v.session_label}`}
                  </option>
                )),
              ])}
            </select>
          )}
        </Field>
        <Field label="Fecha límite (opcional)" error={errors.due_date}>
          {(id) => <input id={id} type="date" value={draft.dueDate} onChange={(e) => set('dueDate')(e.target.value)} />}
        </Field>
        <button type="submit">Asignar</button>
      </fieldset>
    </form>
  )
}

function TaskPanel(props: { taskId: string; account: Account; onChanged: () => void }) {
  const { taskId, account, onChanged } = props
  const [task, setTask] = useState<TaskDetail>()
  const [note, setNote] = useState('')
  const [observation, setObservation] = useState('')
  const [feedback, setFeedback] = useState<Feedback>(null)
  const [busy, setBusy] = useState(false)
  const [ficha, setFicha] = useState(false)

  const load = useCallback(async () => {
    try {
      setTask(await getTask(taskId))
    } catch (error) {
      setFeedback(feedbackOf(error))
    }
  }, [taskId])

  useEffect(() => {
    void load()
  }, [load])

  if (!task) return <Alert feedback={feedback} />

  async function run(action: () => Promise<unknown>, reset?: () => void) {
    setBusy(true)
    setFeedback(null)
    try {
      await action()
      reset?.()
      onChanged()
    } catch (error) {
      setFeedback(feedbackOf(error))
    } finally {
      await load()
      setBusy(false)
    }
  }

  const own = task.assignee_id === account.id
  const inCourse = task.status === 'En curso'
  const practicanteTask = PRACTICANTES.includes(task.assignee_role)
  const canProgress = own && inCourse
  const canReport = own && inCourse && PRACTICANTES.includes(account.role)
  const canClose = own && inCourse && STAFF.includes(account.role)
  const canReview =
    account.role === 'Funcionario' && practicanteTask && !own && task.status === 'Pendiente de revisión'
  const errors = feedback?.fields ?? {}
  const revision = task.revision

  return (
    <article aria-labelledby="task-heading">
      <h2 id="task-heading">{task.title}</h2>
      <Alert feedback={feedback} />
      <p>Estado: {task.status}</p>
      <p>{task.description}</p>
      <p>
        Prioridad {task.priority} · Responsable {task.assignee_identifier}
        {task.due_date ? ` · Fecha límite ${task.due_date}` : ' · Sin fecha límite'}
      </p>

      <h3>Historial de estados</h3>
      <ul>
        {task.status_changes.map((c) => (
          <li key={`${c.changed_at}-${c.to_status}`}>
            {`${c.from_status ?? 'Asignación'} → ${c.to_status}`}
            {c.observation ? ` — ${c.observation}` : ''}
          </li>
        ))}
      </ul>
      <h3>Avances</h3>
      {task.progress.length === 0 ? (
        <p>Sin avances informados.</p>
      ) : (
        <ul>
          {task.progress.map((p) => (
            <li key={p.created_at}>{p.note}</li>
          ))}
        </ul>
      )}

      {(canProgress || canReport || canClose || canReview) && (
        <fieldset disabled={busy}>
          {canProgress && (
            <>
              <Field label="Avance" error={errors.note}>
                {(id) => <textarea id={id} value={note} onChange={(e) => setNote(e.target.value)} />}
              </Field>
              <button
                type="button"
                onClick={() => void run(() => reportProgress(task.id, revision, toText(note)), () => setNote(''))}
              >
                Informar avance
              </button>
            </>
          )}
          {canReport && (
            <button type="button" onClick={() => void run(() => reportCompletion(task.id, revision))}>
              Reportar término
            </button>
          )}
          {canClose && (
            <button type="button" onClick={() => void run(() => closeOwnTask(task.id, revision))}>
              Cerrar tarea
            </button>
          )}
          {canReview && (
            <>
              <button type="button" onClick={() => void run(() => reviewTask(task.id, revision, 'aprobar', null))}>
                Aprobar cierre
              </button>
              <Field label="Observación" error={errors.observation}>
                {(id) => (
                  <textarea id={id} value={observation} onChange={(e) => setObservation(e.target.value)} />
                )}
              </Field>
              <button
                type="button"
                onClick={() =>
                  void run(
                    () => reviewTask(task.id, revision, 'devolver', toText(observation)),
                    () => setObservation(''),
                  )
                }
              >
                Devolver
              </button>
            </>
          )}
        </fieldset>
      )}
      {task.object_type === 'version' && (
        <>
          <button type="button" aria-expanded={ficha} onClick={() => setFicha((open) => !open)}>
            {ficha ? 'Ocultar ficha' : 'Abrir ficha'}
          </button>
          {ficha && <VersionEditor versionId={task.object_id} />}
        </>
      )}
    </article>
  )
}

export function TasksView({ account }: { account: Account }) {
  const [tasks, setTasks] = useState<Task[]>([])
  const [selected, setSelected] = useState<string>()
  const [feedback, setFeedback] = useState<Feedback>(null)

  const refresh = useCallback(async () => {
    try {
      setTasks(await listTasks())
      setFeedback(null)
    } catch (error) {
      setFeedback(feedbackOf(error))
    }
  }, [])

  useEffect(() => {
    void refresh()
  }, [refresh])

  return (
    <>
      <h1>Tareas</h1>
      <p>Cerrar una tarea no certifica contenido.</p>
      {STAFF.includes(account.role) && <AssignForm onCreated={() => void refresh()} />}
      <h2>Tareas autorizadas</h2>
      <Alert feedback={feedback} />
      {tasks.length === 0 ? (
        <p>No hay tareas autorizadas para esta cuenta.</p>
      ) : (
        <ul>
          {tasks.map((t) => (
            <li key={t.id}>
              <button type="button" aria-pressed={selected === t.id} onClick={() => setSelected(t.id)}>
                {taskLabel(t)}
              </button>
            </li>
          ))}
        </ul>
      )}
      {selected && (
        <TaskPanel key={selected} taskId={selected} account={account} onChanged={() => void refresh()} />
      )}
    </>
  )
}
