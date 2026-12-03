import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./AuthContext";
import ProtectedRoute from "./components/ProtectedRoute";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import ParentHome from "./pages/ParentHome";
import QuizPage from "./pages/QuizPage";
import RegisterPage from "./pages/RegisterPage";
import RewardsPage from "./pages/RewardsPage";
import StudentHome from "./pages/StudentHome";
import TopicPage from "./pages/TopicPage";

// The "/" address: visitors see the landing page,
// logged-in users go straight to their own dashboard.
function HomeRoute() {
  const { user, loading } = useAuth();
  if (loading) return <p className="center">Loading...</p>; // stops the landing page flashing for logged-in users
  if (!user) return <LandingPage />;
  return <Navigate to={user.role === "parent" ? "/parent" : "/student"} replace />;
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<HomeRoute />} />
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
            path="/student/rewards"
            element={
              <ProtectedRoute role="student">
                <RewardsPage />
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
