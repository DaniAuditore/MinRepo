import { useEffect, useState } from 'react'
import { getHealth } from '../api/health'
import { Identity } from '../features/identity/Identity'
import '../styles/shell.css'

const messages = {
  checking: 'Comprobando la API…',
  ok: 'API disponible',
  unavailable: 'API no disponible',
}

export function App() {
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
      <header>Repositorio Digital</header>
      <main>
        <h1>Infraestructura de la fase 00</h1>
        <section aria-labelledby="health-heading">
          <h2 id="health-heading">Estado del servicio</h2>
          <p role="status" data-state={status}>{messages[status]}</p>
          <p>Esta comprobación indica si la API responde, no si la base de datos está disponible.</p>
        </section>
        <Identity />
      </main>
    </>
  )
}
