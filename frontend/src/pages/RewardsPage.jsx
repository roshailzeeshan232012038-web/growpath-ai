import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiFetch } from "../api";
import RequestStatus from "../components/RequestStatus";
import TopBar from "../components/TopBar";

// The student's rewards page: the prizes their parent has set up,
// a "Request" button for each, and the status of their requests.
function RewardsPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busyId, setBusyId] = useState(null);

  function load() {
    return apiFetch("/api/rewards").then(setData).catch((err) => setError(err.message));
  }

  useEffect(() => {
    apiFetch("/api/rewards").then(setData).catch((err) => setError(err.message));
  }, []);

  async function requestReward(reward) {
    setBusyId(reward.id);
    setError("");
    setMessage("");
    try {
      await apiFetch(`/api/rewards/${reward.id}/request`, { method: "POST" });
      setMessage(`Request sent for ${reward.emoji} ${reward.title}! Ask your parent to approve it. 🙏`);
      await load();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  }

  if (!data && !error) return <div className="page"><TopBar /><p>Loading rewards...</p></div>;

  return (
    <div className="page">
      <TopBar />
      <Link to="/student" className="back-link">← Back to my subjects</Link>
      <h1>🎁 Rewards</h1>

      {error && <p className="error">{error}</p>}
      {message && <p className="success" aria-live="polite">{message}</p>}

      {data && (
        <>
          <div className="stats">
            <div className="stat card stat-coins">
              <span className="stat-number">🪙 {data.available}</span>
              <span>Coins you can spend</span>
              {data.waiting > 0 && <span className="hint">{data.waiting} waiting for approval</span>}
            </div>
          </div>
          <p className="hint">Coins are only taken when your parent says yes.</p>

          {data.rewards.length === 0 ? (
            <div className="card">
              <p>Your parent hasn't added any rewards yet. Ask them to add some! 😊</p>
            </div>
          ) : (
            <ul className="reward-grid">
              {data.rewards.map((reward) => (
                <li key={reward.id} className={`card reward-card ${reward.can_afford ? "" : "is-locked"}`}>
                  <span className="reward-emoji" aria-hidden="true">{reward.emoji}</span>
                  <span className="reward-title">{reward.title}</span>
                  <span className="reward-cost">🪙 {reward.coin_cost}</span>
                  <button
                    type="button"
                    disabled={!reward.can_afford || busyId === reward.id}
                    onClick={() => requestReward(reward)}
                  >
                    {busyId === reward.id ? "Sending..." : "Request"}
                  </button>
                  {!reward.can_afford && (
                    <span className="hint">You need {reward.coin_cost - data.available} more coins</span>
                  )}
                </li>
              ))}
            </ul>
          )}

          <div className="card my-requests">
            <h2>📋 My requests</h2>
            {data.requests.length === 0 ? (
              <p className="hint">You haven't asked for a reward yet.</p>
            ) : (
              <ul className="request-list">
                {data.requests.map((r) => (
                  <li key={r.id}>
                    <span>{r.reward_emoji} {r.reward_title} <span className="hint">(🪙 {r.coin_cost})</span></span>
                    <RequestStatus status={r.status} />
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </div>
  );
}

export default RewardsPage;
