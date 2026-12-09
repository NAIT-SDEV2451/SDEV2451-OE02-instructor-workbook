import { Navigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'

// Wrap any route that requires the user to be logged in.
// If the user is not authenticated, they are redirected to /login.
// The `replace` prop replaces the current history entry so the user
// cannot press Back to get to the protected page without logging in.
// Pass `requiredRole` to also restrict the route to one role; logged-in
// users with a different role are sent back to the home page.
function ProtectedRoute({ children, requiredRole }) {
  const { user } = useAuth()

  if (!user) {
    return <Navigate to="/login" replace />
  }

  if (requiredRole && user.role !== requiredRole) {
    return <Navigate to="/" replace />
  }

  return children
}

export default ProtectedRoute
