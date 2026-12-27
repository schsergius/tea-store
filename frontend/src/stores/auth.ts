import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { Admin } from '../types'

interface AuthState {
  user: Admin | null
  token: string | null
  setAuth: (token: string, user: Admin) => void
  logout: () => void
  isAuthenticated: () => boolean
  hasRole: (roles: string[]) => boolean
  can: (resource: string, action: string) => boolean
}

export const useAuth = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      setAuth: (token, user) => set({ token, user }),
      logout: () => set({ token: null, user: null }),
      isAuthenticated: () => !!get().token,
      hasRole: (roles) => {
        const user = get().user
        if (!user) return false
        if (user.is_superuser) return true
        return roles.includes(user.username)
      },
      can: () => true,
    }),
    { name: 'tea_admin_auth' },
  ),
)
