import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch } from "../api";

// Small inline styles so this page needs no CSS changes.
// It reuses the same "login-page" and "login-card" look as the login screen.
const switchStyle = { marginTop: "18px", textAlign: "center" };
const hintStyle = { fontSize: "14px", opacity: 0.75, margin: "4px 0 0" };
const successStyle = { color: "#2e8b57", fontWeight: 600 };
const roleRowStyle = { display: "flex", gap: "10px", margin: "8px 0 16px" };

function roleButtonStyle(active) {
  return {
    flex: 1,
    width: "auto",
    marginTop: 0,
    padding: "12px",
    fontSize: "16px",
    fontWeight: 600,
    borderRadius: "10px",
    cursor: "pointer",
    border: "2px solid #2e8b57",
    background: active ? "#2e8b57" : "white",
    color: active ? "white" : "#2e8b57",
  };
}

function RegisterPage() {
  const navigate = useNavigate();

  const [role, setRole] = useState("student");
  const [fullName, setFullName] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [parentUsername, setParentUsername] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    setError("");
    setSuccess("");

    // Friendly checks before we call the server (the server checks again too)
    if (!fullName.trim()) {
      setError("Please enter your full name.");
      return;
    }
    if (!username.trim()) {
      setError("Please choose a username.");
      return;
    }
    if (!password) {
      setError("Please choose a password.");
      return;
    }
    if (role === "student" && !parentUsername.trim()) {
      setError("Please enter your parent's username.");
      return;
    }

    setSubmitting(true);
    try {
      const body = { full_name: fullName, username, password, role };
      if (role === "student") body.parent_username = parentUsername;

      const data = await apiFetch("/api/auth/register", {
        method: "POST",
        body: JSON.stringify(body),
      });
      setSuccess(data.message);
      setTimeout(() => navigate("/login"), 1500);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="login-page">
      <form className="card login-card" onSubmit={handleSubmit} noValidate>
        <Link to="/" className="back-link">← Back to home</Link>
        <h1>🌱 Join GrowPath AI</h1>
        <p className="subtitle">Create your account to start learning.</p>

        <div style={roleRowStyle}>
          <button type="button" style={roleButtonStyle(role === "student")} onClick={() => setRole("student")}>
            🎒 I'm a student
          </button>
          <button type="button" style={roleButtonStyle(role === "parent")} onClick={() => setRole("parent")}>
            👪 I'm a parent
          </button>
        </div>

        <label htmlFor="full_name">Full name</label>
        <input id="full_name" value={fullName} onChange={(e) => setFullName(e.target.value)} required />

        <label htmlFor="username">Username</label>
        <input
          id="username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          autoComplete="username"
          required
        />

        <label htmlFor="password">Password</label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          autoComplete="new-password"
          required
        />
        <p style={hintStyle}>At least 6 characters.</p>

        {role === "student" && (
          <>
            <label htmlFor="parent_username">Parent's username</label>
            <input
              id="parent_username"
              value={parentUsername}
              onChange={(e) => setParentUsername(e.target.value)}
            />
            <p style={hintStyle}>Your parent registers first, then tells you their username.</p>
          </>
        )}

        {error && <p className="error">{error}</p>}
        {success && <p style={successStyle}>✅ {success}</p>}

        <button type="submit" disabled={submitting}>
          {submitting ? "Creating account..." : "Create account"}
        </button>

        <p style={switchStyle}>
          Already have an account? <Link to="/login">Log in</Link>
        </p>
      </form>
    </div>
  );
}

export default RegisterPage;
