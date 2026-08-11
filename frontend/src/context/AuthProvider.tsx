import { useState, type ReactNode } from 'react'
import { setAccessToken, getAccessToken } from '../api/client'
import { authApi } from '../api/auth'
import { AuthContext, type AuthUser } from './AuthContext'

function decodeToken(token: string): AuthUser | null {
  try {
    const base64 = token.split('.')[1]
    const payload = JSON.parse(atob(base64)) as { id: string; email: string }
    return { id: payload.id, email: payload.email }
  } catch {
    return null
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(() => {
    const token = getAccessToken()
    return token ? decodeToken(token) : null
  })

  const login = async (email: string, password: string) => {
    const token = await authApi.login({ email, password })
    setAccessToken(token.access_token)
    setUser(decodeToken(token.access_token))
  }

  const register = async (username: string, email: string, password: string) => {
    await authApi.register({ username, email, password })
  }

  const logout = async () => {
    try {
      await authApi.logout()
    } finally {
      setAccessToken(null)
      setUser(null)
    }
  }

  return (
    <AuthContext.Provider
      value={{ user, isAuthenticated: user !== null, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  )
}
