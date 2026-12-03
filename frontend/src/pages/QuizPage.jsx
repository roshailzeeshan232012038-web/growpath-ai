import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { apiFetch } from "../api";
import BadgePopup from "../components/BadgePopup";
import TopBar from "../components/TopBar";

function QuizPage() {
  const { topicId } = useParams();
  const [quiz, setQuiz] = useState(null);
  const [current, setCurrent] = useState(0);   // which question is showing
  const [answers, setAnswers] = useState({});  // { questionId: optionId }
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  function loadQuiz() {
    setQuiz(null);
    setResult(null);
    setAnswers({});
    setCurrent(0);
    setError("");
    apiFetch(`/api/topics/${topicId}/quiz`)
      .then(setQuiz)
      .catch((err) => setError(err.message));
  }

  useEffect(loadQuiz, [topicId]);

  function choose(questionId, optionId) {
    setAnswers({ ...answers, [questionId]: optionId });
  }

  async function submit() {
    setSubmitting(true);
    setError("");
    try {
      const body = {
        answers: Object.entries(answers).map(([questionId, optionId]) => ({
          question_id: Number(questionId),
          option_id: optionId,
        })),
      };
      const data = await apiFetch(`/api/topics/${topicId}/submit`, {
        method: "POST",
        body: JSON.stringify(body),
      });
      setResult(data);
      window.scrollTo(0, 0);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  if (error && !quiz) return <div className="page"><TopBar /><p className="error">{error}</p></div>;
  if (!quiz) return <div className="page"><TopBar /><p>Loading quiz...</p></div>;
  if (result) return <QuizResult quiz={quiz} result={result} onRetry={loadQuiz} />;

  const question = quiz.questions[current];
  const isLast = current === quiz.questions.length - 1;
  const allAnswered = Object.keys(answers).length === quiz.questions.length;

  return (
    <div className="page">
      <TopBar />
      <Link to={`/student/topic/${topicId}`} className="back-link">← Back to the lesson</Link>

      <div className="card quiz">
        <p className="subject-tag">{quiz.topic_title} quiz</p>
        <div className="progress-bar">
          <div style={{ width: `${((current + 1) / quiz.questions.length) * 100}%` }} />
        </div>
        <p className="hint">Question {current + 1} of {quiz.questions.length}</p>

        <h2>{question.text}</h2>
        <div className="options">
          {question.options.map((option) => (
            <button
              key={option.id}
              className={`option ${answers[question.id] === option.id ? "selected" : ""}`}
              onClick={() => choose(question.id, option.id)}
            >
              {option.text}
            </button>
          ))}
        </div>

        {error && <p className="error">{error}</p>}

        <div className="quiz-nav">
          <button className="secondary" disabled={current === 0} onClick={() => setCurrent(current - 1)}>
            ← Back
          </button>
          {isLast ? (
            <button disabled={!allAnswered || submitting} onClick={submit}>
              {submitting ? "Checking..." : "Finish quiz ✅"}
            </button>
          ) : (
            <button disabled={!answers[question.id]} onClick={() => setCurrent(current + 1)}>
              Next →
            </button>
          )}
        </div>
      </div>
    </div>
  );
}

// Shows the score, the recommendation and feedback for every question.
function QuizResult({ quiz, result, onRetry }) {
  const emoji = result.percentage >= 80 ? "🏆" : result.percentage >= 50 ? "👍" : "💪";
  const rec = result.recommendation;
  const [showBadges, setShowBadges] = useState(result.new_badges.length > 0);
  const closeBadges = useCallback(() => setShowBadges(false), []);

  // Find the text of an option from its id.
  function optionText(questionId, optionId) {
    const question = quiz.questions.find((q) => q.id === questionId);
    return question.options.find((o) => o.id === optionId)?.text;
  }

  return (
    <div className="page">
      <TopBar />
      {showBadges && <BadgePopup badges={result.new_badges} onClose={closeBadges} />}
      <div className="card result">
        <div className="result-emoji">{emoji}</div>
        <h1>You scored {result.score} out of {result.total} ({result.percentage}%)</h1>

        {/* Coins earned for this quiz */}
        <div className="coin-reward" aria-live="polite">
          {result.coins_earned > 0 ? (
            <>
              <p className="coin-pop" aria-label={`You earned ${result.coins_earned} coins`}>
                +{result.coins_earned} <span className="coin-spin" aria-hidden="true">🪙</span>
              </p>
              <ul className="coin-reasons">
                {result.coin_reasons.map((r, index) => (
                  <li key={index}>{r.label} <strong>+{r.amount}</strong></li>
                ))}
              </ul>
            </>
          ) : (
            !result.coin_message && <p>No new coins this time. Beat your best score to earn more! 💪</p>
          )}
          {result.coin_message && <p className="coin-cap">{result.coin_message}</p>}
          <p className="hint">Your coins: 🪙 {result.new_balance}</p>
          {result.streak > 0 && (
            <p className="streak-line">🔥 {result.streak}-day streak{result.streak >= 3 ? "! Keep it up!" : ""}</p>
          )}
        </div>

        <h2 className="smart-title">🧠 Smart feedback</h2>
        <div className={`recommendation rec-${rec.type}`}>
          <p>{rec.message}</p>
          {rec.type === "next_topic" && (
            <Link to={`/student/topic/${rec.topic_id}`} className="button-link">Go to {rec.topic_title} →</Link>
          )}
          {rec.type === "revise" && (
            <Link to={`/student/topic/${quiz.topic_id}`} className="button-link">Read the lesson again 📖</Link>
          )}
        </div>

        <div className="strength-grid">
          <div className="strength-box strength-strong">
            <h3>💪 Strong topics</h3>
            {result.strong_topics.length === 0 ? (
              <p className="hint">Score 80% or more in a quiz to add a strong topic!</p>
            ) : (
              <ul>
                {result.strong_topics.map((t) => (
                  <li key={t.topic_id}>{t.topic_title} <span className="hint">({t.subject_name}, best {t.best_percentage}%)</span></li>
                ))}
              </ul>
            )}
          </div>
          <div className="strength-box strength-weak">
            <h3>🎯 Needs more practice</h3>
            {result.weak_topics.length === 0 ? (
              <p className="hint">Nothing here. Great job! 🎉</p>
            ) : (
              <ul>
                {result.weak_topics.map((t) => (
                  <li key={t.topic_id}>{t.topic_title} <span className="hint">({t.subject_name}, best {t.best_percentage}%)</span></li>
                ))}
              </ul>
            )}
          </div>
        </div>

        <div className="practice-box">
          <h3>📝 Recommended practice</h3>
          <ul>
            {result.practice.map((p, index) => (
              <li key={index}>
                {p.topic_id ? <Link to={`/student/topic/${p.topic_id}`}>{p.message}</Link> : p.message}
              </li>
            ))}
          </ul>
        </div>
        <p className="hint">Smart feedback is worked out from all your quiz scores.</p>
        <div className="result-actions">
          <button onClick={onRetry}>Try the quiz again 🔁</button>
          <Link to="/student" className="button-link secondary-link">Back to my subjects</Link>
        </div>
      </div>

      <h2>Let's check your answers</h2>
      {result.results.map((r, index) => (
        <div key={r.question_id} className={`card review ${r.is_correct ? "review-correct" : "review-wrong"}`}>
          <p className="review-question">{index + 1}. {r.question_text}</p>
          <p>{r.is_correct ? "✅" : "❌"} Your answer: <strong>{optionText(r.question_id, r.selected_option_id)}</strong></p>
          {!r.is_correct && (
            <p>✔️ Correct answer: <strong>{optionText(r.question_id, r.correct_option_id)}</strong></p>
          )}
          <p className="explanation">💡 {r.explanation}</p>
        </div>
      ))}
    </div>
  );
}

export default QuizPage;
