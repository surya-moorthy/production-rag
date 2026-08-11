import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function Home() {
  const { isAuthenticated } = useAuth()

  return (
    <div className="page hero">
      <h1>Production RAG</h1>
      <p>
        A document-driven RAG application. Log in to access your dashboard.
      </p>
      {isAuthenticated ? (
        <Link to="/dashboard" className="btn btn-primary">
          Go to dashboard
        </Link>
      ) : (
        <div className="hero-actions">
          <Link to="/register" className="btn btn-primary">
            Get started
          </Link>
          <Link to="/login" className="btn btn-ghost">
            Log in
          </Link>
        </div>
      )}
    </div>
  )
}

export default Home
