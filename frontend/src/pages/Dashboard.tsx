import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { authApi } from '../api/auth'
import { ApiError } from '../api/client'
import type { JWTPayload } from '../api/auth'

function Dashboard() {
  const { user } = useAuth()
  const [me, setMe] = useState<JWTPayload | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let cancelled = false

    authApi
      .me()
      .then((data) => {
        if (!cancelled) setMe(data)
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(err instanceof ApiError ? err.message : 'Failed to load profile.')
        }
      })

    return () => {
      cancelled = true
    }
  }, [])

  return (
    <div className="page">
      <h1>Dashboard</h1>
      <p>Welcome back, {user?.email}!</p>

      <div className="card">
        <h2>Profile (from protected endpoint)</h2>
        {me ? (
          <dl>
            <div>
              <dt>ID</dt>
              <dd>{me.id}</dd>
            </div>
            <div>
              <dt>Email</dt>
              <dd>{me.email}</dd>
            </div>
          </dl>
        ) : error ? (
          <p className="form-error">{error}</p>
        ) : (
          <p>Loading...</p>
        )}
      </div>
    </div>
  )
}

export default Dashboard
