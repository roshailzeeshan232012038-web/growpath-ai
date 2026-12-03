import { useCallback, useState } from "react";
import { Link } from "react-router-dom";
import { TRY_QUESTIONS } from "../../landingContent";
import Confetti from "./Confetti";
import { makeConfetti } from "./makeConfetti";

// Chosen once when the page first loads
const FIRST_QUESTION = Math.floor(Math.random() * TRY_QUESTIONS.length);

// One quick question that anyone can try without logging in.
// The questions are written in landingContent.js (no server needed).
function TryQuestion() {
  const [index, setIndex] = useState(FIRST_QUESTION);
  const [picked, setPicked] = useState(null); // the option the visitor chose
  const [confetti, setConfetti] = useState([]);

  const q = TRY_QUESTIONS[index];
  const answered = picked !== null;
  const correct = picked === q.answer;

  function choose(option) {
    if (answered) return; // one try per question
    setPicked(option);
    if (option === q.answer) {
      const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (!reduceMotion) setConfetti(makeConfetti());
    }
  }

  function tryAnother() {
    // Pick a different random question
    let next = index;
    while (next === index) {
      next = Math.floor(Math.random() * TRY_QUESTIONS.length);
    }
    setIndex(next);
    setPicked(null);
    setConfetti([]);
  }

  const clearConfetti = useCallback(() => setConfetti([]), []);

  function optionClass(option) {
    if (!answered) return "landing-option";
    if (option === q.answer) return "landing-option is-correct";
    if (option === picked) return "landing-option is-wrong";
    return "landing-option is-faded";
  }

  return (
    <div className="landing-question-card">
      <Confetti pieces={confetti} onDone={clearConfetti} />
      <span className={`landing-subject landing-subject-${q.subject.toLowerCase()}`}>
        {q.subject === "Maths" ? "🔢" : "📖"} {q.subject}
      </span>
      <h3 className="landing-question">{q.question}</h3>

      <div className="landing-options">
        {q.options.map((option) => (
          <button
            key={option}
            type="button"
            className={optionClass(option)}
            onClick={() => choose(option)}
            disabled={answered && option !== picked && option !== q.answer}
          >
            {option}
          </button>
        ))}
      </div>

      <div aria-live="polite">
        {answered && (
          <p className={correct ? "landing-feedback is-correct" : "landing-feedback is-wrong"}>
            {correct ? "✅ Correct! Well done! 🎉" : `❌ Nice try! The answer is "${q.answer}".`}
          </p>
        )}
      </div>

      {answered && (
        <div className="landing-question-actions">
          <button type="button" className="landing-btn landing-btn-blue" onClick={tryAnother}>
            Try another 🔄
          </button>
          <Link to="/register" className="landing-btn landing-btn-orange">
            Sign up to play more! 🚀
          </Link>
        </div>
      )}
    </div>
  );
}

export default TryQuestion;
