import { useEffect, useState } from 'react'
import { getHealth } from '../api/health'
import { Identity } from '../features/identity/Identity'
import type { Account } from '../features/identity/account'
import { RequestsView } from '../features/records/RequestsView'
import { ResolutionsView } from '../features/records/ResolutionsView'
import { SessionsView } from '../features/sessions/SessionsView'
import { TasksView } from '../features/tasks/TasksView'
import { TraceView } from '../features/traceability/TraceView'
import '../styles/shell.css'

const messages = {
  checking: 'Comprobando la API…',
  ok: 'API disponible',
  unavailable: 'API no disponible',
}

const VIEWS = ['Estado', 'Sesiones', 'Solicitudes', 'Resoluciones', 'Tareas', 'Trazabilidad'] as const
type View = (typeof VIEWS)[number]

function HealthView() {
  const [status, setStatus] = useState<keyof typeof messages>('checking')

  useEffect(() => {
    const controller = new AbortController()
    async function check() {
      try {
        const health = await getHealth(controller.signal)
        if (!controller.signal.aborted) setStatus(health.status)
      } catch {
        if (!controller.signal.aborted) setStatus('unavailable')
      }
    }
    void check()
    return () => controller.abort()
  }, [])

  return (
    <>
      <h1>Infraestructura de la fase 00</h1>
      <section aria-labelledby="health-heading">
        <h2 id="health-heading">Estado del servicio</h2>
        <p role="status" data-state={status}>{messages[status]}</p>
        <p>Esta comprobación indica si la API responde, no si la base de datos está disponible.</p>
      </section>
    </>
  )
}

function BusinessViews({ account }: { account: Account }) {
  const [view, setView] = useState<View>('Estado')

  return (
    <>
      <nav aria-label="Secciones">
        {VIEWS.map((name) => (
          <button
            key={name}
            type="button"
            aria-current={view === name ? 'page' : undefined}
            onClick={() => setView(name)}
          >
            {name}
          </button>
        ))}
      </nav>
      {view !== 'Estado' && <section aria-label={view}>
        {view === 'Sesiones' && <SessionsView />}
        {view === 'Solicitudes' && <RequestsView />}
        {view === 'Resoluciones' && <ResolutionsView />}
        {view === 'Tareas' && <TasksView account={account} />}
        {view === 'Trazabilidad' && <TraceView account={account} />}
      </section>}
    </>
  )
}

export function App() {
  return (
    <>
      <header>Repositorio Digital</header>
      <main>
        <HealthView />
        <Identity>{(account) => <BusinessViews account={account} />}</Identity>
      </main>
    </>
  )
}
