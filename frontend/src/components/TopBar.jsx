import { Link } from "react-router-dom";
import { useAuth } from "../AuthContext";

// The green bar at the top of every logged-in page.
function TopBar() {
  const { user, logout } = useAuth();
  const home = user?.role === "parent" ? "/parent" : "/student";

  return (
    <header className="top-bar">
      <Link to={home} className="brand">
        🌱 GrowPath AI{user?.role === "parent" ? " · Parent" : ""}
      </Link>
      <div className="top-bar-right">
        <span className="user-name">{user?.full_name}</span>
        <button className="secondary" onClick={logout}>Log out</button>
      </div>
    </header>
  );
}

export default TopBar;
