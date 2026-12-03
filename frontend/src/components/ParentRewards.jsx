import { useEffect, useState } from "react";
import { apiFetch } from "../api";
import RequestStatus from "./RequestStatus";

// Parent side of rewards: create prizes, remove them, and approve or reject requests.
// onCoinsChanged lets the parent dashboard refresh the child's coin balance after an approval.
function ParentRewards({ onCoinsChanged }) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [title, setTitle] = useState("");
  const [emoji, setEmoji] = useState("🎁");
  const [cost, setCost] = useState("");
  const [busy, setBusy] = useState(false);

  function load() {
    return apiFetch("/api/parent/rewards").then(setData).catch((err) => setError(err.message));
  }

  useEffect(() => {
    apiFetch("/api/parent/rewards").then(setData).catch((err) => setError(err.message));
  }, []);

  async function run(action) {
    setBusy(true);
    setError("");
    try {
      await action();
      await load();
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function addReward(event) {
    event.preventDefault();
    if (!title.trim()) return setError("Please give the reward a name.");
    if (!cost) return setError("Please enter how many coins it costs.");
    run(async () => {
      await apiFetch("/api/parent/rewards", {
        method: "POST",
        body: JSON.stringify({ title, emoji, coin_cost: Number(cost) }),
      });
      setTitle("");
      setCost("");
    });
  }

  function decide(id, decision) {
    run(async () => {
      await apiFetch(`/api/parent/redemptions/${id}/${decision}`, { method: "POST" });
      onCoinsChanged();
    });
  }

  function removeReward(id) {
    run(() => apiFetch(`/api/parent/rewards/${id}`, { method: "DELETE" }));
  }

  if (!data) return error ? <p className="error">{error}</p> : null;

  const pending = data.requests.filter((r) => r.status === "pending");
  const answered = data.requests.filter((r) => r.status !== "pending");

  return (
    <section className="parent-rewards">
      <h2>🎁 Rewards</h2>
      <p className="hint">
        Rewards are promises between you and your child. GrowPath never buys anything or asks for payment.
      </p>
      {error && <p className="error">{error}</p>}

      <div className="card">
        <h3>⏳ Waiting for your answer</h3>
        {pending.length === 0 ? (
          <p className="hint">No requests right now.</p>
        ) : (
          <ul className="request-list">
            {pending.map((r) => (
              <li key={r.id}>
                <span>
                  <strong>{r.student_name}</strong> wants {r.reward_emoji} {r.reward_title}{" "}
                  <span className="hint">(🪙 {r.coin_cost}, {r.created_at})</span>
                </span>
                <span className="request-actions">
                  <button type="button" disabled={busy} onClick={() => decide(r.id, "approve")}>Approve ✅</button>
                  <button type="button" className="secondary" disabled={busy} onClick={() => decide(r.id, "reject")}>Reject</button>
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="card">
        <h3>Your rewards</h3>
        {data.rewards.length === 0 ? (
          <p className="hint">No rewards yet. Add one below!</p>
        ) : (
          <ul className="request-list">
            {data.rewards.map((r) => (
              <li key={r.id}>
                <span>{r.emoji} {r.title} <span className="hint">(🪙 {r.coin_cost})</span></span>
                <button type="button" className="secondary" disabled={busy} onClick={() => removeReward(r.id)}>Remove</button>
              </li>
            ))}
          </ul>
        )}

        <form className="reward-form" onSubmit={addReward} noValidate>
          <h3>Add a reward</h3>
          <div className="reward-form-row">
            <label>
              Emoji
              <select value={emoji} onChange={(e) => setEmoji(e.target.value)}>
                {data.emoji_choices.map((choice) => <option key={choice} value={choice}>{choice}</option>)}
              </select>
            </label>
            <label className="reward-form-title">
              Reward
              <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Pizza night" maxLength={60} />
            </label>
            <label>
              Coins
              <input type="number" min="10" max="5000" value={cost} onChange={(e) => setCost(e.target.value)} placeholder="300" />
            </label>
          </div>
          <button type="submit" disabled={busy}>Add reward ➕</button>
        </form>
      </div>

      {answered.length > 0 && (
        <div className="card">
          <h3>Past requests</h3>
          <ul className="request-list">
            {answered.map((r) => (
              <li key={r.id}>
                <span>{r.student_name}: {r.reward_emoji} {r.reward_title} <span className="hint">(🪙 {r.coin_cost})</span></span>
                <RequestStatus status={r.status} />
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}

export default ParentRewards;
