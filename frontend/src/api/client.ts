const TOKEN_KEY = 'access_token'

export const API_BASE_URL: string =
  import.meta.env.VITE_API_BASE_URL ?? ''

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

export function getAccessToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setAccessToken(token: string | null): void {
  if (token) {
    localStorage.setItem(TOKEN_KEY, token)
  } else {
    localStorage.removeItem(TOKEN_KEY)
  }
}

async function refreshAccessToken(): Promise<string> {
  const res = await fetch(`${API_BASE_URL}/auth/refresh-token`, {
    method: 'POST',
    credentials: 'include',
  })

  if (!res.ok) {
    throw new ApiError('Session expired, please log in again.', res.status)
  }

  const data = (await res.json()) as { access_token: string }
  setAccessToken(data.access_token)
  return data.access_token
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const token = getAccessToken()

  const config: RequestInit = {
    ...options,
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  }

  let res = await fetch(`${API_BASE_URL}${path}`, config)

  if (res.status === 401 && token) {
    const freshToken = await refreshAccessToken()
    config.headers = {
      ...config.headers,
      Authorization: `Bearer ${freshToken}`,
    }
    res = await fetch(`${API_BASE_URL}${path}`, config)
  }

  const text = await res.text()
  const data = text ? (JSON.parse(text) as T) : ({} as T)

  if (!res.ok) {
    const detail = (data as { detail?: string }).detail
    throw new ApiError(detail ?? 'Something went wrong.', res.status)
  }

  return data
}
