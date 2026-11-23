import { useEffect, useState } from "react";

const API_URL = "http://localhost:8000";

function App() {
  const [message, setMessage] = useState("Connecting to the backend...");
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch(`${API_URL}/api/health`)
      .then((response) => response.json())
      .then((data) => setMessage(data.message))
      .catch(() => setError("Could not reach the backend. Is it running?"));
  }, []);

  return (
    <div style={{ fontFamily: "sans-serif", textAlign: "center", marginTop: "80px" }}>
      <h1>🌱 GrowPath AI</h1>
      {error ? <p style={{ color: "red" }}>{error}</p> : <p>{message}</p>}
    </div>
  );
}

export default App;