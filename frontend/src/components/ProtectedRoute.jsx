import { Navigate } from "react-router-dom";
import { useAuth } from "../AuthContext";

// Only shows the page if the user is logged in with the right role.
function ProtectedRoute({ role, children }) {
  const { user, loading } = useAuth();

  if (loading) return <p className="center">Loading...</p>;
  if (!user) return <Navigate to="/login" replace />;
  if (user.role !== role) return <Navigate to="/" replace />;

  return children;
}

export default ProtectedRoute;
