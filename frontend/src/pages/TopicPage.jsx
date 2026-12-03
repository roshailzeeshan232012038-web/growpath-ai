import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { apiFetch } from "../api";
import TopBar from "../components/TopBar";
import TutorChat from "../components/TutorChat";

function TopicPage() {
  const { topicId } = useParams(); // the number in the address, e.g. /student/topic/3
  const [topic, setTopic] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch(`/api/topics/${topicId}`)
      .then(setTopic)
      .catch((err) => setError(err.message));
  }, [topicId]);

  if (error) return <div className="page"><TopBar /><p className="error">{error}</p></div>;
  if (!topic) return <div className="page"><TopBar /><p>Loading lesson...</p></div>;

  return (
    <div className="page">
      <TopBar />
      <Link to="/student" className="back-link">← Back to my subjects</Link>

      <div className="card lesson">
        <p className="subject-tag">{topic.subject_name}</p>
        <h1>{topic.title}</h1>
        <div className="lesson-text">{topic.lesson_content}</div>
        <Link to={`/student/topic/${topic.id}/quiz`} className="button-link">
          I'm ready, start the quiz! 🚀
        </Link>
      </div>

      <TutorChat topicId={topic.id} />
    </div>
  );
}

export default TopicPage;
