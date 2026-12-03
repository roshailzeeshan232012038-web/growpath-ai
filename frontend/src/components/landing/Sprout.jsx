import { useState } from "react";
import { SPROUT_MESSAGES } from "../../landingContent";

// Sprout the mascot. Click (or tap, or press Enter) to make Sprout wave
// and say a random fun fact or some encouragement.
function Sprout() {
  const [message, setMessage] = useState("Hi! I'm Sprout. Tap me for a fun fact! 👋");
  const [waveCount, setWaveCount] = useState(0); // changing this restarts the wave animation

  function handleClick() {
    // Pick a random message that is different from the one showing now
    let next = message;
    while (next === message) {
      next = SPROUT_MESSAGES[Math.floor(Math.random() * SPROUT_MESSAGES.length)];
    }
    setMessage(next);
    setWaveCount((count) => count + 1);
  }

  return (
    <div className="landing-sprout">
      <p className="landing-bubble" aria-live="polite">{message}</p>
      <button
        type="button"
        className="landing-sprout-button"
        onClick={handleClick}
        aria-label="Sprout the mascot. Press for a fun fact."
      >
        <span className="landing-sprout-face" aria-hidden="true">🌱</span>
        <span key={waveCount} className="landing-sprout-hand" aria-hidden="true">👋</span>
      </button>
      <p className="landing-sprout-name">Sprout</p>
    </div>
  );
}

export default Sprout;
