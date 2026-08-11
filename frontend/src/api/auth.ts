import { apiRequest } from './client'

export interface User {
  id: string
  username: string
  email: string
}

export interface RegisterPayload {
  username: string
  email: string
  password: string
}

export interface LoginPayload {
  email: string
  password: string
}

export interface Token {
  access_token: string
  token_type: string
}

export interface JWTPayload {
  id: string
  email: string
  exp: string
}

export const authApi = {
  register(payload: RegisterPayload): Promise<User> {
    return apiRequest<User>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  login(payload: LoginPayload): Promise<Token> {
    return apiRequest<Token>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },

  forgotPassword(email: string): Promise<Record<string, unknown>> {
    return apiRequest('/auth/forgot-password', {
      method: 'POST',
      body: JSON.stringify({ email }),
    })
  },

  resetPassword(token: string, new_password: string): Promise<Record<string, unknown>> {
    return apiRequest('/auth/reset-password', {
      method: 'POST',
      body: JSON.stringify({ token, new_password }),
    })
  },

  logout(): Promise<Record<string, unknown>> {
    return apiRequest('/auth/logout', {
      method: 'POST',
    })
  },

  me(): Promise<JWTPayload> {
    return apiRequest<JWTPayload>('/users/protected')
  },
}
