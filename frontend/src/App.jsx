import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import LoginPage from "./pages/LoginPage";
import ParentHome from "./pages/ParentHome";
import QuizPage from "./pages/QuizPage";
import RegisterPage from "./pages/RegisterPage";
import StudentHome from "./pages/StudentHome";
import TopicPage from "./pages/TopicPage";

// Sends the user to the right home page based on their role.
function HomeRedirect() {
  const { user, loading } = useAuth();
  if (loading) return <p className="center">Loading...</p>;
  if (!user) return <Navigate to="/login" replace />;
  return <Navigate to={user.role === "parent" ? "/parent" : "/student"} replace />;
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomeRedirect />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route
            path="/student"
            element={
              <ProtectedRoute role="student">
                <StudentHome />
              </ProtectedRoute>
            }
          />
          <Route
            path="/student/topic/:topicId"
            element={
              <ProtectedRoute role="student">
                <TopicPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/student/topic/:topicId/quiz"
            element={
              <ProtectedRoute role="student">
                <QuizPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/parent"
            element={
              <ProtectedRoute role="parent">
                <ParentHome />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
