import { useEffect, useState } from 'react'
import type { FormEvent } from 'react'
import { api, errorOf } from '../../api/http'
import { ROLES } from './account'
import type { Account } from './account'

export function Accounts({ directorId, onSessionEnd }: {
  directorId: string
  onSessionEnd: () => void
}) {
  const [accounts, setAccounts] = useState<Account[]>([])
  const [busy, setBusy] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let ignore = false
    async function load() {
      try {
        const records = await api<Account[]>('/api/accounts')
        if (!ignore) setAccounts(records)
      } catch (failure) {
        if (ignore) return
        const result = errorOf(failure)
        if (result.status === 401) onSessionEnd()
        else setError(result.message)
      } finally {
        if (!ignore) setBusy(false)
      }
    }
    void load()
    return () => { ignore = true }
  }, [onSessionEnd])

  async function update(operation: () => Promise<void>) {
    setBusy(true)
    setError('')
    try {
      await operation()
    } catch (failure) {
      const result = errorOf(failure)
      if (result.status === 401) onSessionEnd()
      else setError(result.message)
    } finally {
      setBusy(false)
    }
  }

  function create(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const body = Object.fromEntries(new FormData(form))
    void update(async () => {
      const account = await api<Account>('/api/accounts', { method: 'POST', body })
      setAccounts((current) => [...current, account])
      form.reset()
    })
  }

  function deactivate(account: Account) {
    if (!window.confirm(`¿Desactivar la cuenta ${account.identifier}?`)) return
    void update(async () => {
      const changed = await api<Account>(`/api/accounts/${account.id}/deactivate`, { method: 'POST' })
      if (changed.id === directorId) onSessionEnd()
      else setAccounts((current) => current.map((entry) => entry.id === changed.id ? changed : entry))
    })
  }

  return (
    <section aria-labelledby="accounts-heading">
      <h3 id="accounts-heading">Administrar cuentas</h3>
      {error && <p role="alert">{error}</p>}
      <form onSubmit={create}>
        <fieldset disabled={busy}>
          <label>Identificador <input name="identifier" autoComplete="off" required maxLength={128} /></label>
          <label>Rol <select name="role" defaultValue="Funcionario">
            {ROLES.map((role) => <option key={role}>{role}</option>)}
          </select></label>
          <label>Contraseña inicial <input name="password" type="password" autoComplete="new-password" required minLength={12} maxLength={1024} /></label>
          <button type="submit">Crear cuenta</button>
        </fieldset>
      </form>
      <table>
        <caption>Cuentas registradas</caption>
        <thead><tr><th scope="col">Identificador</th><th scope="col">Rol</th><th scope="col">Estado</th><th scope="col">Acción</th></tr></thead>
        <tbody>
          {accounts.map((account) => (
            <tr key={account.id}>
              <th scope="row">{account.identifier}</th>
              <td>{account.role}</td><td>{account.active ? 'Activa' : 'Inactiva'}</td>
              <td>{account.active && <button disabled={busy} onClick={() => deactivate(account)}>Desactivar {account.identifier}</button>}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}
