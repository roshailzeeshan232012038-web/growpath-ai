import { useState } from "react";
import { apiFetch } from "../api";

// Chat box where the student asks the AI tutor ("Sprout") questions.
function TutorChat({ topicId }) {
  const [messages, setMessages] = useState([
    { from: "tutor", text: "Hi! I'm Sprout 🌱. Ask me anything about this lesson!" },
  ]);
  const [question, setQuestion] = useState("");
  const [waiting, setWaiting] = useState(false);

  async function handleAsk(event) {
    event.preventDefault();
    const text = question.trim();
    if (!text || waiting) return;

    setMessages((old) => [...old, { from: "student", text }]);
    setQuestion("");
    setWaiting(true);

    try {
      const data = await apiFetch("/api/tutor/ask", {
        method: "POST",
        body: JSON.stringify({ question: text, topic_id: topicId }),
      });
      setMessages((old) => [...old, { from: "tutor", text: data.answer }]);
    } catch (err) {
      setMessages((old) => [...old, { from: "tutor", text: err.message }]);
    } finally {
      setWaiting(false);
    }
  }

  return (
    <div className="card tutor">
      <h2>🤖 Ask Sprout, your AI helper</h2>
      <div className="chat">
        {messages.map((m, index) => (
          <div key={index} className={`bubble bubble-${m.from}`}>
            {m.text}
          </div>
        ))}
        {waiting && <div className="bubble bubble-tutor">Sprout is thinking... 🤔</div>}
      </div>
      <form className="chat-form" onSubmit={handleAsk}>
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="Type your question..."
          maxLength={500}
          aria-label="Your question for Sprout"
        />
        <button type="submit" disabled={waiting || !question.trim()}>Ask</button>
      </form>
      <p className="hint">Sprout is a computer helper and can make mistakes. Check with your teacher if unsure.</p>
    </div>
  );
}

export default TutorChat;
