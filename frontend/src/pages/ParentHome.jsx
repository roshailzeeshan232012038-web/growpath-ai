import { useEffect, useState } from "react";
import { apiFetch } from "../api";
import { useAuth } from "../AuthContext";
import ParentRewards from "../components/ParentRewards";
import StatusBadge from "../components/StatusBadge";
import TopBar from "../components/TopBar";

function ParentHome() {
  const { user } = useAuth();
  const [children, setChildren] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch("/api/parent/children")
      .then(setChildren)
      .catch((err) => setError(err.message));
  }, []);

  // After a reward is approved, reload so the child's coin balance is up to date
  function reloadChildren() {
    apiFetch("/api/parent/children")
      .then(setChildren)
      .catch((err) => setError(err.message));
  }

  return (
    <div className="page">
      <TopBar />
      <h1>Welcome, {user.full_name}</h1>
      {error && <p className="error">{error}</p>}
      {children === null && !error && <p>Loading progress...</p>}
      {children?.length === 0 && <p>No children are linked to your account yet.</p>}

      {children?.map((child) => (
        <section key={child.student_id} className="child">
          <h2>📊 {child.student_name}'s progress</h2>

          <div className="stats">
            <div className="stat card">
              <span className="stat-number">{child.topics_mastered}/{child.topics_total}</span>
              <span>Topics mastered</span>
            </div>
            <div className="stat card">
              <span className="stat-number">
                {child.average_percentage === null ? "–" : `${child.average_percentage}%`}
              </span>
              <span>Average quiz score</span>
            </div>
            <div className="stat card">
              <span className="stat-number">{child.topics.reduce((sum, t) => sum + t.attempts, 0)}</span>
              <span>Quizzes taken</span>
            </div>
            <div className="stat card stat-coins">
              <span className="stat-number">🪙 {child.coin_balance}</span>
              <span>Coin balance</span>
            </div>
            <div className="stat card stat-streak">
              <span className="stat-number">🔥 {child.streak}</span>
              <span>Day streak</span>
            </div>
          </div>

          <div className="card">
            <h3>🏅 Badges earned</h3>
            {child.earned_badges.length === 0 ? (
              <p className="hint">No badges yet. They will appear here as {child.student_name} earns them.</p>
            ) : (
              <ul className="parent-badges">
                {child.earned_badges.map((b) => (
                  <li key={b.code}><span aria-hidden="true">{b.emoji}</span> {b.name} <span className="hint">({b.earned_at})</span></li>
                ))}
              </ul>
            )}
          </div>

          <div className="card next-steps">
            <h3>🎯 How you can help at home</h3>
            <ul>
              {child.recommendations.map((r, index) => <li key={index}>{r.message}</li>)}
            </ul>
          </div>

          <div className="card">
            <h3>Topics</h3>
            <table>
              <thead>
                <tr><th>Subject</th><th>Topic</th><th>Best score</th><th>Attempts</th><th>Status</th></tr>
              </thead>
              <tbody>
                {child.topics.map((t) => (
                  <tr key={t.topic_id}>
                    <td>{t.subject_name}</td>
                    <td>{t.topic_title}</td>
                    <td>{t.best_percentage === null ? "–" : `${t.best_percentage}%`}</td>
                    <td>{t.attempts}</td>
                    <td><StatusBadge status={t.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="card">
            <h3>Recent quizzes</h3>
            {child.recent_attempts.length === 0 ? (
              <p className="hint">No quizzes taken yet.</p>
            ) : (
              <table>
                <thead>
                  <tr><th>Date</th><th>Topic</th><th>Score</th></tr>
                </thead>
                <tbody>
                  {child.recent_attempts.map((a, index) => (
                    <tr key={index}>
                      <td>{a.created_at}</td>
                      <td>{a.subject_name} · {a.topic_title}</td>
                      <td>{a.score}/{a.total} ({a.percentage}%)</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </section>
      ))}

      {children?.length > 0 && <ParentRewards onCoinsChanged={reloadChildren} />}
    </div>
  );
}

export default ParentHome;
