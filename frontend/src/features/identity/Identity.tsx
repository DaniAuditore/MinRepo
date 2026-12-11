import { useCallback, useEffect, useState } from 'react'
import type { FormEvent, ReactNode } from 'react'
import { api, errorOf } from '../../api/http'
import { Accounts } from './Accounts'
import type { Account } from './account'

export function Identity({ children }: { children?: (account: Account) => ReactNode }) {
  const [account, setAccount] = useState<Account>()
  const [busy, setBusy] = useState(true)
  const [error, setError] = useState('')
  const endSession = useCallback(() => setAccount(undefined), [])

  useEffect(() => {
    let ignore = false
    async function restore() {
      try {
        const current = await api<Account>('/api/auth/me')
        if (!ignore && current.active) setAccount(current)
      } catch (failure) {
        if (!ignore && errorOf(failure).status !== 401) setError(errorOf(failure).message)
      } finally {
        if (!ignore) setBusy(false)
      }
    }
    void restore()
    return () => { ignore = true }
  }, [])

  async function login(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const body = Object.fromEntries(new FormData(form))
    setBusy(true)
    setError('')
    try {
      setAccount(await api<Account>('/api/auth/login', { method: 'POST', body }))
      form.reset()
    } catch (failure) {
      setError(errorOf(failure).message)
    } finally {
      setBusy(false)
    }
  }

  async function logout() {
    setBusy(true)
    setError('')
    try {
      await api('/api/auth/logout', { method: 'POST' })
      setAccount(undefined)
    } catch (failure) {
      const result = errorOf(failure)
      if (result.status === 401) setAccount(undefined)
      else setError(result.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <section aria-labelledby="identity-heading">
      <h2 id="identity-heading">{account ? 'Sesión actual' : 'Acceso al repositorio'}</h2>
      {error && <p role="alert">{error}</p>}
      {account ? (
        <>
          <p>{account.identifier} · {account.role}</p>
          <button disabled={busy} onClick={() => void logout()}>Cerrar sesión</button>
          {account.role === 'Dirección' && (
            <Accounts directorId={account.id} onSessionEnd={endSession} />
          )}
          {children?.(account)}
        </>
      ) : (
        <form onSubmit={(event) => void login(event)}>
          <fieldset disabled={busy}>
            <label>Identificador <input name="identifier" autoComplete="username" required maxLength={128} /></label>
            <label>Contraseña <input name="password" type="password" autoComplete="current-password" required maxLength={1024} /></label>
            <button type="submit">Iniciar sesión</button>
          </fieldset>
        </form>
      )}
    </section>
  )
}
