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
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([apiFetch("/api/subjects"), apiFetch("/api/progress/me")])
      .then(([subjectData, progressData]) => {
        setSubjects(subjectData);
        setProgress(progressData);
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
    </div>
  );
}

export default StudentHome;
