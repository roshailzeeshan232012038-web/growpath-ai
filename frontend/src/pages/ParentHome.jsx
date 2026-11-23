import { useAuth } from "../AuthContext";

function ParentHome() {
  const { user, logout } = useAuth();

  return (
    <div className="page">
      <header className="top-bar">
        <span>🌱 GrowPath AI · Parent</span>
        <button className="secondary" onClick={logout}>Log out</button>
      </header>
      <div className="card">
        <h1>Welcome, {user.full_name}</h1>
        <p>Here you will see your child's learning progress.</p>
        <p className="hint">(The progress dashboard will appear here on Day 6.)</p>
      </div>
    </div>
  );
}

export default ParentHome;