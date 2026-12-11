export const ROLES = ['Dirección', 'Funcionario', 'ACADE', 'Pregrado'] as const

export type Account = {
  id: string
  identifier: string
  role: (typeof ROLES)[number]
  active: boolean
}
