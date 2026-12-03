import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { apiFetch } from "../api";
import { useAuth } from "../AuthContext";
import StatusBadge from "../components/StatusBadge";
import TopBar from "../components/TopBar";

const SUBJECT_ICONS = { English: "📖", Maths: "🔢" };

function StudentHome() {
  const { user } = useAuth();
  const [subjects, setSubjects] = useState([]);
  const [progress, setProgress] = useState(null);
  const [coins, setCoins] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([apiFetch("/api/subjects"), apiFetch("/api/progress/me"), apiFetch("/api/coins/me")])
      .then(([subjectData, progressData, coinData]) => {
        setSubjects(subjectData);
        setProgress(progressData);
        setCoins(coinData);
      })
      .catch((err) => setError(err.message));
  }, []);

  // Look up the status of a topic from the progress data.
  function statusOf(topicId) {
    const row = progress?.topics.find((t) => t.topic_id === topicId);
    return row ? row.status : "not_started";
  }

  return (
    <div className="page">
      <TopBar />
      <h1>Hi {user.full_name}! 👋</h1>
      {error && <p className="error">{error}</p>}

      {progress && (
        <div className="stats">
          <div className="stat card">
            <span className="stat-number">{progress.topics_mastered}/{progress.topics_total}</span>
            <span>Topics mastered</span>
          </div>
          <div className="stat card">
            <span className="stat-number">
              {progress.average_percentage === null ? "–" : `${progress.average_percentage}%`}
            </span>
            <span>Average score</span>
          </div>
          {coins && (
            <div className="stat card stat-coins">
              <span className="stat-number">🪙 {coins.balance}</span>
              <span>My coins</span>
              <span className="hint">{coins.earned_today}/{coins.daily_cap} earned today</span>
            </div>
          )}
        </div>
      )}

      {progress && (
        <div className="card next-steps">
          <h2>⭐ Your next steps</h2>
          <ul>
            {progress.recommendations.map((r, index) => (
              <li key={index}>
                {r.topic_id ? <Link to={`/student/topic/${r.topic_id}`}>{r.message}</Link> : r.message}
              </li>
            ))}
          </ul>
        </div>
      )}

      {subjects.map((subject) => (
        <section key={subject.id}>
          <h2>{SUBJECT_ICONS[subject.name] || "📚"} {subject.name}</h2>
          <div className="topic-grid">
            {subject.topics.map((topic) => (
              <Link key={topic.id} to={`/student/topic/${topic.id}`} className="card topic-card">
                <span className="topic-title">{topic.title}</span>
                <StatusBadge status={statusOf(topic.id)} />
              </Link>
            ))}
          </div>
        </section>
      ))}

      {coins && (
        <div className="card coin-history">
          <h2>🪙 My coins</h2>
          <p className="hint">
            Earn coins: +10 for finishing a topic the first time · +5 for scoring 80% or more · +5 for beating your best score
          </p>
          {coins.history.length === 0 ? (
            <p>Finish a quiz to earn your first coins! 🚀</p>
          ) : (
            <ul className="coin-list">
              {coins.history.map((event, index) => (
                <li key={index}>
                  <span className={event.amount > 0 ? "coin-amount plus" : "coin-amount minus"}>
                    {event.amount > 0 ? `+${event.amount}` : event.amount} 🪙
                  </span>
                  <span className="coin-reason">{event.reason}</span>
                  <span className="hint coin-date">{event.created_at}</span>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}

export default StudentHome;
