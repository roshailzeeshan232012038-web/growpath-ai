import { useState } from "react";

// A card that flips over when clicked or tapped (works on phones, not hover-only).
// Front: big icon + title. Back: the text or list passed in as "children".
function FlipCard({ icon, title, colour, children }) {
  const [flipped, setFlipped] = useState(false);

  function flip() {
    setFlipped((value) => !value);
  }

  return (
    <div className={`landing-flip landing-flip-${colour} ${flipped ? "is-flipped" : ""}`} onClick={flip}>
      <div className="landing-flip-inner">
        {/* Only the side that is showing can be read and tabbed to */}
        <div className="landing-flip-face landing-flip-front" aria-hidden={flipped}>
          <span className="landing-flip-icon" aria-hidden="true">{icon}</span>
          <h3>{title}</h3>
          <button type="button" className="landing-flip-hint" tabIndex={flipped ? -1 : 0} aria-label={`Flip the ${title} card`}>
            Tap to flip ↻
          </button>
        </div>
        <div className="landing-flip-face landing-flip-back" aria-hidden={!flipped}>
          <h3>{title}</h3>
          {children}
          <button type="button" className="landing-flip-hint" tabIndex={flipped ? 0 : -1} aria-label={`Flip the ${title} card back`}>
            Flip back ↺
          </button>
        </div>
      </div>
    </div>
  );
}

export default FlipCard;
